import re
import sqlite3

from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "knowledge.db"

TOP_RESULTS = 8
MAX_CONTEXT_LENGTH = 12000
CANDIDATE_LIMIT = 100


STOP_WORDS = {
    "a", "an", "the", "is", "are",
    "was", "were", "be", "been",
    "what", "which", "who", "when",
    "where", "why", "how",
    "do", "does", "did",
    "can", "could", "would", "should",
    "have", "has", "had",
    "you", "your", "yours", "ur",
    "i", "me", "my",
    "it", "its", "they", "them",
    "this", "that", "these", "those",
    "to", "of", "in", "on", "at",
    "for", "from", "with", "about",
    "and", "or", "as", "by",
    "please", "tell", "explain"
}


PERSONAL_PATTERNS = [
    r"\byour experience\b",
    r"\byour background\b",
    r"\byour career\b",
    r"\byour homelab\b",
    r"\byour project",
    r"\byour previous\b",
    r"\byour certification",
    r"\babout yourself\b",
    r"\bhave you\b",
    r"\bdid you\b",
    r"\bwhy should we hire\b",
    r"\bwhat have you\b",
    r"\bwhat did you\b"
]


TOPIC_SOURCES = {
    "homelab": [
        "homelab.md",
        "star_stories.md",
        "career_story.md",
        "resume.docx"
    ],

    "career": [
        "resume.docx",
        "career_story.md",
        "linkedin_profile.md",
        "interview_profile.md",
        "star_stories.md"
    ],

    "certifications": [
        "certifications.md",
        "resume.docx",
        "career_story.md"
    ],

    "routing": [
        "routing_switching.md",
        "networking_fundamentals.md",
        "network_troubleshooting.md"
    ],

    "fundamentals": [
        "networking_fundamentals.md",
        "routing_switching.md",
        "network_troubleshooting.md"
    ],

    "troubleshooting": [
        "network_troubleshooting.md",
        "routing_switching.md",
        "network_tools.md"
    ],

    "security": [
        "fortinet_security.md",
        "routing_switching.md",
        "network_troubleshooting.md"
    ],

    "cloud": [
        "cloud_networking.md",
        "networking_fundamentals.md",
        "network_troubleshooting.md"
    ],

    "tools": [
        "network_tools.md",
        "network_troubleshooting.md"
    ],

    "experience": [
        "resume.docx",
        "career_story.md",
        "interview_profile.md",
        "homelab.md",
        "star_stories.md",
        "linkedin_profile.md"
    ]
}


def normalize_question(question):

    question = (question or "").lower().strip()

    replacements = {
        r"\bur\b": "your",
        r"\bu\b": "you",
        r"\babt\b": "about",
        r"\bhave u\b": "have you"
    }

    for pattern, replacement in replacements.items():

        question = re.sub(
            pattern,
            replacement,
            question
        )

    return question


def is_personal_question(question):

    question = normalize_question(question)

    return any(
        re.search(pattern, question)
        for pattern in PERSONAL_PATTERNS
    )


def detect_topic(question):

    question = normalize_question(question)

    if re.search(
        r"\b(have you|did you|your experience|"
        r"production environment|professionally)\b",
        question
    ):
        return "experience"

    if re.search(
        r"\b(homelab|home lab|portfolio|nextcloud|"
        r"github actions|self-hosted runner)\b",
        question
    ):
        return "homelab"

    if re.search(
        r"\b(certification|certifications|"
        r"certified|qualification|qualifications)\b",
        question
    ):
        return "certifications"

    if re.search(
        r"\b(yourself|career|background|previous job|"
        r"previous role|hire you|work experience)\b",
        question
    ):
        return "career"

    if re.search(
        r"\b(fortinet|fortigate|firewall|ipsec|"
        r"security policy|ips|utm)\b",
        question
    ):
        return "security"

    if re.search(
        r"\b(azure|aws|vnet|vpc|nsg|"
        r"expressroute|cloud networking)\b",
        question
    ):
        return "cloud"

    if re.search(
        r"\b(troubleshoot|troubleshooting|"
        r"diagnose|not working|cannot connect|"
        r"failure|failed|issue|problem)\b",
        question
    ):
        return "troubleshooting"

    if re.search(
        r"\b(ospf|bgp|eigrp|rip|vlan|"
        r"stp|rstp|etherchannel|hsrp|"
        r"vrrp|routing|switching|trunk)\b",
        question
    ):
        return "routing"

    if re.search(
        r"\b(wireshark|gns3|packet tracer|"
        r"solarwinds|putty|securecrt|"
        r"snmp|netflow|syslog)\b",
        question
    ):
        return "tools"

    if re.search(
        r"\b(tcp|udp|ip|ipv4|ipv6|"
        r"subnet|subnetting|arp|dns|"
        r"dhcp|nat|osi|ethernet|mac|"
        r"gateway|icmp)\b",
        question
    ):
        return "fundamentals"

    if is_personal_question(question):

        return "career"

    return "general"


def extract_keywords(question):

    question = normalize_question(question)

    words = re.findall(
        r"[a-zA-Z0-9]+",
        question
    )

    keywords = []

    for word in words:

        if word in STOP_WORDS:
            continue

        if word not in keywords:
            keywords.append(word)

    return keywords[:20]


def build_search_query(keywords):

    return " OR ".join(
        f'"{word}"'
        for word in keywords
    )


def get_keyword_candidates(connection, keywords):

    if not keywords:
        return []

    query = build_search_query(keywords)

    return connection.execute(
        """
        SELECT
            rowid,
            source,
            heading,
            category,
            content,
            bm25(
                knowledge,
                2.0,
                4.0,
                0.0,
                1.0
            ) AS score

        FROM knowledge

        WHERE knowledge MATCH ?

        ORDER BY score

        LIMIT ?
        """,
        (query, CANDIDATE_LIMIT)
    ).fetchall()


def get_topic_candidates(connection, topic):

    sources = TOPIC_SOURCES.get(topic, [])

    if not sources:
        return []

    placeholders = ",".join(
        "?" for _ in sources
    )

    return connection.execute(
        f"""
        SELECT
            rowid,
            source,
            heading,
            category,
            content,
            0 AS score

        FROM knowledge

        WHERE source IN ({placeholders})

        ORDER BY rowid
        """,
        sources
    ).fetchall()


def calculate_relevance(
    row,
    question,
    keywords,
    topic
):

    source = row["source"]
    heading = row["heading"].lower()
    content = row["content"].lower()
    category = row["category"]

    preferred_sources = TOPIC_SOURCES.get(
        topic,
        []
    )

    relevance = 0.0

    # Prefer topic-specific documents.

    if source in preferred_sources:

        position = preferred_sources.index(source)

        relevance += max(
            4,
            20 - position * 4
        )

    # Keyword relevance.

    heading_words = set(
        re.findall(r"[a-z0-9]+", heading)
    )

    content_words = set(
        re.findall(r"[a-z0-9]+", content)
    )

    for keyword in keywords:

        if keyword in heading_words:
            relevance += 8

        if keyword in content_words:
            relevance += 3

    # Preserve a limited FTS ranking signal.

    relevance += min(
        10,
        max(0, -float(row["score"]))
    )

    # Prefer appropriate knowledge categories.

    if topic in {
        "homelab",
        "career",
        "certifications",
        "experience"
    }:

        if category == "personal":
            relevance += 12

    elif category == "technical":

        relevance += 12

    # Homelab-specific prioritisation.

    if topic == "homelab":

        important_headings = [
            "overview",
            "architecture",
            "implementation",
            "deployment",
            "github actions",
            "ci/cd",
            "self-hosted runner",
            "monitoring",
            "portfolio",
            "nextcloud",
            "completed",
            "infrastructure"
        ]

        for phrase in important_headings:

            if phrase in heading:
                relevance += 10

        if source == "homelab.md":
            relevance += 15

        if heading.strip() == "objective":
            relevance -= 20

        if "current development version" in heading:
            relevance -= 25

    # Prioritise verified experience boundaries.

    if topic == "experience":

        boundary_phrases = [
            "experience boundaries",
            "professional experience",
            "unfamiliar technologies",
            "experience level",
            "cw pharmaceutical"
        ]

        for phrase in boundary_phrases:

            if phrase in heading:
                relevance += 20

        if source == "resume.docx":
            relevance += 8

    # Prefer definitions for basic questions.

    if question.startswith(
        ("what is", "what are", "define")
    ):

        if any(
            keyword in heading_words
            for keyword in keywords
        ):
            relevance += 12

        if any(
            phrase in heading
            for phrase in [
                "definition",
                "overview",
                "fundamentals",
                "what is"
            ]
        ):
            relevance += 8

        if any(
            phrase in heading
            for phrase in [
                "troubleshooting",
                "verification commands",
                "need to practise"
            ]
        ):
            relevance -= 10

    # Prioritise exact technical definitions.

    technical_topics = {
        "routing",
        "fundamentals",
        "troubleshooting",
        "security",
        "cloud",
        "tools"
    }

    if topic in technical_topics and keywords:

        matched = set(keywords) & (
            heading_words | content_words
        )

        if not matched:
            return -1000

        if question.startswith(
            ("what is", "what are", "define")
        ):

            target = " ".join(keywords)

            if heading.strip() == target:
                relevance += 100

            if heading.strip() == f"what is {target}?":
                relevance += 100

            if any(
                keyword in heading_words
                for keyword in keywords
            ):

                if "why" in heading:
                    relevance += 25

                if "characteristics" in heading:
                    relevance += 20

                if "difference between" in heading:
                    if "difference" not in question:
                        relevance -= 25

    # Avoid very short fragments.

    if len(content.split()) < 15:
        relevance -= 15

    return relevance


def search_knowledge(question):

    if not DB_PATH.exists():

        raise FileNotFoundError(
            "Knowledge database not found. "
            "Run services.index_documents first."
        )

    question = normalize_question(question)

    if not question:
        return []

    keywords = extract_keywords(question)
    topic = detect_topic(question)

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    try:

        keyword_candidates = get_keyword_candidates(
            connection,
            keywords
        )

        topic_candidates = get_topic_candidates(
            connection,
            topic
        )

        # Merge candidates without duplicate row IDs.

        candidates = {}

        for row in keyword_candidates:
            candidates[row["rowid"]] = row

        for row in topic_candidates:

            if row["rowid"] not in candidates:
                candidates[row["rowid"]] = row

        ranked = sorted(
            candidates.values(),
            key=lambda row: calculate_relevance(
                row,
                question,
                keywords,
                topic
            ),
            reverse=True
        )

        results = []
        seen_content = set()
        source_counts = {}

        for row in ranked:

            normalized_content = re.sub(
                r"\s+",
                " ",
                row["content"].lower()
            ).strip()

            if not normalized_content:
                continue

            if normalized_content in seen_content:
                continue

            source = row["source"]
            count = source_counts.get(source, 0)

            # Allow broader coverage for homelab questions.

            source_limit = (
                6 if topic == "homelab" else 4
            )

            if count >= source_limit:
                continue

            relevance = calculate_relevance(
                row,
                question,
                keywords,
                topic
            )

            if relevance <= 0:
                continue

            seen_content.add(normalized_content)
            source_counts[source] = count + 1

            result = dict(row)
            result["relevance"] = relevance

            results.append(result)

            if len(results) >= TOP_RESULTS:
                break

        return results

    finally:

        connection.close()


def retrieve_context(question):

    question = (question or "").strip()

    if not question:
        return ""

    results = search_knowledge(question)

    sections = []
    current_length = 0

    for result in results:

        section = (
            f"Source: {result['source']}\n"
            f"Section: {result['heading']}\n"
            f"Category: {result['category']}\n"
            f"{result['content']}"
        )

        additional_length = len(section) + 7

        if (
            current_length + additional_length
            > MAX_CONTEXT_LENGTH
        ):
            continue

        sections.append(section)
        current_length += additional_length

    return "\n\n---\n\n".join(sections)