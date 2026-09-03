from dataclasses import dataclass, field

OPERATOR_TIP = "I have another question"
HANDOFF_TEXT = "An operator is online. Type your question here and a specialist will reply."
GREETINGS = {"hello", "hi", "hey", "salom", "assalom", "assalomu alaykum"}

NODES = {
    "apply": {
        "label": "I want to apply for a job",
        "reply": "Great — we help professionals apply for remote roles with THE SYSTEM LLC. Pick a question below, or open the form.",
        "cta": {"label": "Open application form", "action": "apply"},
        "children": ["apply-roles", "apply-req", "apply-time"],
    },
    "apply-roles": {
        "label": "What roles are available?",
        "reply": "We focus on remote-ready roles such as operations, customer support, sales support, and admin. We match you based on your skills.",
        "cta": {"label": "Open application form", "action": "apply"},
        "children": ["apply-which", "apply-how"],
    },
    "apply-req": {
        "label": "What are the requirements?",
        "reply": "Most roles need reliable internet, professional communication, and solid English. Specific tools depend on the role — we guide you during screening.",
        "cta": {"label": "Open application form", "action": "apply"},
        "children": ["apply-english", "apply-experience"],
    },
    "apply-time": {
        "label": "How long does review take?",
        "reply": "We typically review submissions within 1–3 business days. Timing depends on role fit and current openings.",
        "children": ["apply-after"],
    },
    "apply-which": {
        "label": "Which role fits me?",
        "reply": "Share your background in the application — language, tools, and hours. Our team will suggest the best match.",
        "cta": {"label": "Open application form", "action": "apply"},
        "children": [],
    },
    "apply-how": {
        "label": "How do I apply?",
        "reply": "Open the application form, add your details, and submit. You will get a confirmation, then our team reviews your profile.",
        "cta": {"label": "Open application form", "action": "apply"},
        "children": [],
    },
    "apply-english": {
        "label": "What English level do I need?",
        "reply": "Clear written English is enough for most support and operations roles. We confirm this during screening.",
        "children": [],
    },
    "apply-experience": {
        "label": "Do I need experience?",
        "reply": "Relevant experience helps, but we also train motivated candidates. Tell us what you have done and we will advise.",
        "children": [],
    },
    "apply-after": {
        "label": "What happens after I apply?",
        "reply": "Our team reviews your profile. If there is a match, we shortlist you and follow up using only the contact methods you authorized.",
        "children": [],
    },
    "application-help": {
        "label": "I need help with my application",
        "reply": "Happy to help. What part of your application needs support?",
        "cta": {"label": "Contact support", "action": "contact"},
        "children": ["help-email", "help-update", "help-after"],
    },
    "help-email": {
        "label": "I did not get a confirmation email",
        "reply": "Check spam/junk first. If nothing arrives, contact support with the email you used and we will look it up.",
        "cta": {"label": "Contact support", "action": "contact"},
        "children": [],
    },
    "help-update": {
        "label": "How do I update my profile?",
        "reply": "Reply to your application confirmation or use Contact Us with your name and email. We will help update your details.",
        "cta": {"label": "Contact support", "action": "contact"},
        "children": [],
    },
    "help-after": {
        "label": "What happens after I apply?",
        "reply": "After you apply, our team reviews your profile. If there is a match, we shortlist you and follow up.",
        "children": [],
    },
    "training": {
        "label": "I have a question about training",
        "reply": "Our Academy prepares candidates for remote work with practical skills and career support.",
        "cta": {"label": "Explore Academy", "to": "/academy/overview"},
        "children": ["train-courses", "train-free", "train-lab"],
    },
    "train-courses": {
        "label": "What courses do you offer?",
        "reply": "Academy covers remote work essentials, communication, CRM/operations, and Career Lab practice.",
        "cta": {"label": "Explore Academy", "to": "/academy/overview"},
        "children": [],
    },
    "train-free": {
        "label": "Is training free?",
        "reply": "Core readiness pathways are designed to be accessible. Some advanced tracks may vary — check Academy for current offerings.",
        "children": [],
    },
    "train-lab": {
        "label": "How does Career Lab work?",
        "reply": "Career Lab is practice with real workplace tasks, feedback, and interview preparation before you join a client team.",
        "children": [],
    },
    "hire": {
        "label": "I want to hire talent",
        "reply": "We connect businesses with pre-vetted remote talent. Pick a question below, or send a hiring request.",
        "cta": {"label": "Hire remote talent", "action": "hire"},
        "children": ["hire-roles", "hire-process", "hire-speed"],
    },
    "hire-roles": {
        "label": "What roles can you fill?",
        "reply": "Operations, customer support, sales enablement, CRM, and similar remote functions.",
        "cta": {"label": "Hire remote talent", "action": "hire"},
        "children": [],
    },
    "hire-process": {
        "label": "How does hiring work?",
        "reply": "Tell us the role → we align on requirements → we match vetted talent → you interview and hire with our support.",
        "children": [],
    },
    "hire-speed": {
        "label": "How fast can we start?",
        "reply": "Most clients receive a vetted shortlist within 48–72 hours, depending on the role.",
        "children": [],
    },
    "consultation": {
        "label": "I need a consultation",
        "reply": "We can walk through hiring goals, timelines, and the best next step for your team.",
        "cta": {"label": "Book a consultation", "to": "/businesses/book-a-call"},
        "children": ["consult-long", "consult-prepare", "consult-who"],
    },
    "consult-long": {
        "label": "How long is a consultation?",
        "reply": "Consultations usually take 20–30 minutes.",
        "children": [],
    },
    "consult-prepare": {
        "label": "What should I prepare?",
        "reply": "Bring role goals, timeline, and any tools your team uses.",
        "children": [],
    },
    "consult-who": {
        "label": "Who will I speak with?",
        "reply": "A hiring specialist will guide next steps and answer questions about talent and process.",
        "children": [],
    },
    "partner": {
        "label": "I have a partnership question",
        "reply": "We partner with universities, trainers, and organizations to prepare and refer strong candidates.",
        "cta": {"label": "Become a partner", "action": "partner"},
        "children": ["partner-who", "partner-gain", "partner-ref"],
    },
    "partner-who": {
        "label": "Who can become a partner?",
        "reply": "Training providers, universities, and organizations that prepare career-ready candidates.",
        "children": [],
    },
    "partner-gain": {
        "label": "What do partners gain?",
        "reply": "Clearer pathways for learners and stronger placement outcomes. We handle screening and matching.",
        "children": [],
    },
    "partner-ref": {
        "label": "How do referrals work?",
        "reply": "Partners refer candidates; we screen, match, and support placement. We keep you updated on outcomes.",
        "children": [],
    },
}

ROOT_IDS = ("apply", "application-help", "training", "hire", "consultation", "partner")


@dataclass
class BotTurn:
    replies: list[str] = field(default_factory=list)
    tips: list[str] = field(default_factory=list)
    cta: dict | None = None
    node: str = ""
    phase: str = "bot"


def topic_label(topic: str | None) -> str:
    raw = (topic or "").strip()
    if not raw:
        return ""
    item = NODES.get(raw.lower()) or NODES.get(raw)
    if item:
        return item["label"]
    return raw


def _by_id(node_id: str | None):
    if not node_id:
        return None, ""
    key = node_id.strip()
    if key in NODES:
        return NODES[key], key
    return None, ""


def _by_label(text: str):
    q = (text or "").strip().lower()
    if not q:
        return None, ""
    if q == OPERATOR_TIP.lower():
        return {"label": OPERATOR_TIP, "reply": HANDOFF_TEXT, "children": [], "cta": None}, "operator"
    for key, item in NODES.items():
        if item["label"].lower() == q:
            return item, key
    return None, ""


def _tips_for(node: dict) -> list[str]:
    children = node.get("children") or []
    tips = [NODES[cid]["label"] for cid in children if cid in NODES]
    if tips:
        tips.append(OPERATOR_TIP)
    return tips


def resolve_turn(text: str, topic: str | None, phase: str) -> BotTurn | None:
    if (phase or "bot") == "live":
        return None

    q = (text or "").strip()
    node, node_id = _by_label(q)
    if not node and topic:
        maybe, maybe_id = _by_id(topic)
        if maybe and q.lower() == maybe["label"].lower():
            node, node_id = maybe, maybe_id

    if node_id == "operator":
        return BotTurn(replies=[HANDOFF_TEXT], phase="live", node="operator")

    if node:
        tips = _tips_for(node)
        if tips:
            return BotTurn(
                replies=[node["reply"]],
                tips=tips,
                cta=node.get("cta"),
                node=node_id,
                phase="bot",
            )
        return BotTurn(
            replies=[node["reply"], HANDOFF_TEXT],
            cta=node.get("cta"),
            node=node_id,
            phase="live",
        )

    if q.lower() in GREETINGS:
        return BotTurn(
            replies=["Hello! Choose a category above, or type your question."],
            phase="bot",
        )

    return BotTurn(replies=[HANDOFF_TEXT], phase="live", node="handoff")
