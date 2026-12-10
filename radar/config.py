"""Every assumption a GTM head might want to argue with lives here.

Change a weight or an assumption, re-run `python -m radar.build`, and the ranking and dashboard update.
Nothing here is Telnyx internal data. Product facts come from telnyx.com and Telnyx job posts;
volumes, prices and shares are planning assumptions and are labelled as such.
"""

# The 0-100 score. Must add up to 100.
WEIGHTS = {
    "workload_fit": 25,     # how close the segment is to a usage-heavy voice / voice AI workload Telnyx wins
    "voice_volume": 20,     # size of the account's call traffic (1-5 band) = usage ARR potential
    "timing": 20,           # dated public triggers (voice AI rollout, funding, regulation), decayed by age
    "displacement": 15,     # how open the current voice vendor is to a second carrier or a swap
    "ai_maturity": 10,      # voice AI already live or piloting = a workload the FDE can move in weeks
    "cycle_speed": 5,       # digital natives close in a quarter, PSU-style procurement does not
    "reference_value": 5,   # how much the logo helps the next India deal
}

SEGMENT_FIT = {
    "voice_ai_isv": 1.00,   # Indian voice AI platforms: pure usage, latency-sensitive, need numbers + SIP + models
    "bfsi_nbfc": 0.95,      # NBFCs and insurers: collections, renewals, sales calls at scale
    "digital_native": 0.90, # e-commerce, quick commerce, fintech, travel: support and delivery calls
    "bpo_cx": 0.85,         # BPO / CX operators: carriers into their dialers, AI agents per client program
    "bfsi_bank": 0.80,      # banks: huge volume, slower and heavier compliance
    "healthcare": 0.75,     # booking, reminders, pharmacy and lab follow-ups
    "gcc": 0.70,            # Global Capability Centres: global numbering + AI for parent-company CX
}

SEGMENT_LABEL = {
    "voice_ai_isv": "Voice AI platform (ISV)",
    "bfsi_nbfc": "NBFC / insurance",
    "digital_native": "Digital native",
    "bpo_cx": "BPO / CX operator",
    "bfsi_bank": "Bank",
    "healthcare": "Healthcare",
    "gcc": "Global Capability Centre",
}

CITY_LABEL = {
    "BLR": "Bengaluru", "MUM": "Mumbai", "NCR": "Delhi NCR", "PUN": "Pune",
    "HYD": "Hyderabad", "CHE": "Chennai",
}

# Monthly voice minutes by volume band. Analyst bands for sizing only, not reported figures.
MINUTES_BY_BAND = {1: 300_000, 2: 1_500_000, 3: 6_000_000, 4: 20_000_000, 5: 60_000_000}
# Pipeline maths defaults (editable in the dashboard). Planning assumptions, not Telnyx pricing.
DEFAULT_RATE_PER_MIN_USD = 0.015      # blended voice + AI per minute for the first workload
DEFAULT_FIRST_WORKLOAD_SHARE = 0.15   # share of the account's minutes the first workload moves
DEFAULT_WORKLOADS_AT_MATURITY = 3     # "one workload becomes three" (from the job post)

ATTENTION_LEVELS = [(10, "Tier 1"), (40, "Named"), (10**6, "Watch")]  # by rank: top 10, next 30, rest

# Who sells it. Voice AI platforms are a carrier sale to a builder; everything else is a pod sale.
def route_for(segment: str, band: int) -> str:
    if segment == "voice_ai_isv":
        return "ISV / platform"
    return "Pod: enterprise" if band >= 4 else "Pod: velocity"

AI_MATURITY = {"production": 1.0, "pilot": 0.6, "unknown": 0.3, "none": 0.1}
CYCLE_SPEED = {"fast": 1.0, "medium": 0.6, "slow": 0.25}

# Incumbent voice vendor (where public) and how open it is to Telnyx as a second carrier or a swap.
INCUMBENTS = {
    "exotel": {"label": "Exotel", "open": 0.55,
               "card": "Domestic cloud telephony with deep telco interconnects; claims over half of India's voice AI streaming traffic (its own claim, Apr 2026). Don't fight on domestic termination. Land as the second carrier for failover, then the global numbers and the inference layer."},
    "vobiz": {"label": "Vobiz", "open": 0.7,
              "card": "Young Bengaluru voice AI telephony player (founded 2025). Sell owned network, global reach, inference next to the media path and enterprise SLAs as the platform scales."},
    "twilio": {"label": "Twilio", "open": 0.85,
               "card": "Global incumbent. Classic displacement on per-minute cost, latency over a private backbone and voice AI on the same network. Lead with a side-by-side on one number range."},
    "plivo": {"label": "Plivo", "open": 0.8,
              "card": "Developer CPaaS with Indian roots. Compare on media quality, owned network and the AI stack; offer a parallel trunk for a measured bake-off."},
    "domestic_ct": {"label": "Domestic cloud telephony", "open": 0.65,
                    "card": "Ozonetel, Knowlarity, MyOperator and peers run the agent desktop and IVR. Keep them; plug Telnyx in under the AI agent workload via SIP."},
    "telco_direct": {"label": "Telco direct (PRI / SIP)", "open": 0.4,
                     "card": "Airtel, Jio, Tata Communications or Vodafone Idea direct. Don't rip out the trunks; add a new AI workload on a Telnyx SIP connection and grow from there."},
    "voice_stack": {"label": "Voice model vendor", "open": 0.75,
                    "card": "Uses a TTS / voice AI vendor (e.g. ElevenLabs) with telephony bought separately. Pitch fewer hops: numbers, SIP, STT/TTS and the model on one network."},
    "voice_ai_isv": {"label": "Voice AI platform", "open": 0.7,
                     "card": "Runs voice AI through an Indian platform. Partner, don't displace: sell to that platform as its carrier, or co-sell the enterprise a second region."},
    "unknown": {"label": "Not public", "open": 0.6,
                "card": "Vendor not public. First call question: who carries your AI calls today, and what happens when that carrier has an outage?"},
}

# The first workload the AE + FDE pod lands, by segment. Telnyx products from telnyx.com/india and the FDE India post.
WORKLOADS = {
    "voice_ai_isv": {"name": "Second carrier for India AI traffic",
                     "ae": "Sell a failover trunk with written latency and uptime targets; price on usage with a 90-day ramp.",
                     "fde": "Stand up Elastic SIP via the Mumbai anchorsite, port one number range, A/B latency against the incumbent, wire Indic STT/TTS as an option."},
    "bfsi_nbfc": {"name": "Voice AI agent for EMI / premium reminders",
                  "ae": "Sell one collections or renewal program with a cost-per-resolved-call target; pre-clear DPDP and A2P declaration with compliance.",
                  "fde": "Build the Hindi + English agent on Telnyx Voice AI, hand-off to human queues, call recording and consent logging; run on declared CLIs."},
    "digital_native": {"name": "Inbound AI for order status and delivery calls",
                       "ae": "Sell a support-cost play on one call type (WISMO, cancellations); land with a usage commit.",
                       "fde": "Local numbers + WhatsApp on the same number, Voice AI agent with live order API lookups, human fallback."},
    "bpo_cx": {"name": "Carrier + AI agent for one client program",
               "ae": "Sell per program, not per company; the BPO resells the outcome to its client.",
               "fde": "Bring-your-own-carrier SIP into the BPO's dialer, add an AI agent for tier-0 calls, report minutes and containment per program."},
    "bfsi_bank": {"name": "AI overflow for card and loan service lines",
                  "ae": "Enter via the digital or contact-centre head with an overflow pilot; plan for InfoSec, RBI outsourcing and DPDP reviews early.",
                  "fde": "SIP into the existing IVR / CCaaS, AI agent for top three intents on 1600-series CLIs, data-residency design documented."},
    "healthcare": {"name": "Appointment booking and reminder agent",
                   "ae": "Sell no-show reduction and front-desk load per hospital or lab network.",
                   "fde": "Inbound booking agent with live slot APIs, outbound reminders, multilingual TTS, consent and recording settings."},
    "gcc": {"name": "Global numbers + SIP for the parent's CX run from India",
            "ae": "Sell to the GCC head as a cost and control story across US / UK numbers; parent signs, India runs it.",
            "fde": "Global DIDs and SIP into the GCC's contact centre, one AI workload on Telnyx Inference, observability for the parent's audit."},
}

# Entry personas by segment: titles only, never named people.
PERSONAS = {
    "voice_ai_isv": ["CTO / co-founder", "Head of Telephony or Platform Engineering", "VP Partnerships"],
    "bfsi_nbfc": ["Chief Digital Officer", "Head of Collections Strategy", "Head of Contact Centre"],
    "digital_native": ["VP Customer Experience", "Head of Support Engineering", "Director, Platform Engineering"],
    "bpo_cx": ["Chief Digital / AI Officer", "Head of Solutions (CX tech)", "VP Client Delivery, voice programs"],
    "bfsi_bank": ["Head of Phone Banking / Contact Centre", "Chief Digital Officer", "CISO (security review)"],
    "healthcare": ["Chief Digital Officer", "Head of Patient Experience", "CTO"],
    "gcc": ["GCC Site Leader / MD", "Head of Customer Operations Technology", "Head of Enterprise Architecture"],
}

TRIGGER_WEIGHT = {
    "ai_adoption": 1.0,        # voice AI live or scaling: a workload exists now
    "funding": 0.9,            # fresh money at a voice AI platform = traffic growth and vendor review
    "product_launch": 0.7,     # new voice product = new telephony need
    "regulatory": 0.5,         # TRAI / DPDP changes force a calling-stack review
    "competitor_signal": 0.5,  # named on a competitor's customer list: displacement or second-carrier opening
    "hiring": 0.6,             # hiring voice / telephony / contact-centre engineers
    "leadership_change": 0.5,
}
HALF_LIFE_DAYS = 120
TIMING_CAP = 1.6

TRIGGER_ANGLE = {
    "ai_adoption": "Voice AI is already live here. Offer the network and media path under it: latency, failover, cost per minute.",
    "funding": "New money and traffic growth. Platforms review carriers before scale, not after an outage.",
    "product_launch": "A new voice product needs numbers, SIP and low latency in India. Offer the FDE for the launch.",
    "regulatory": "TRAI's 2026 rules make every automated caller declare A2P use and CLIs. Lead with a compliant calling design.",
    "competitor_signal": "Named on a competitor's customer list. Pitch a second carrier for resilience, then compete on the numbers.",
    "hiring": "Hiring for voice or telephony. A sponsor and budget are forming.",
    "leadership_change": "New leader in seat: the first 100 days are when vendors get reviewed.",
}

# Keywords for the live news collector.
NEWS_RULES = [
    ("funding", ["raises", "funding", "series a", "series b", "series c", "seed round", "investment led by"]),
    ("ai_adoption", ["voice ai", "voicebot", "voice bot", "ai agent", "conversational ai", "ai calls", "genai"]),
    ("product_launch", ["launches", "unveils", "introduces"]),
    ("regulatory", ["trai", "dlt", "dpdp", "a2p", "1600 series", "140 series", "spam call"]),
    ("leadership_change", ["appoints", "names new", "joins as", "elevated to"]),
    ("competitor_signal", ["exotel", "twilio", "plivo", "ozonetel", "knowlarity", "vobiz"]),
]
JOB_KEYWORDS = ["voice", "telephony", "sip", "contact center", "contact centre", "conversational", "speech", "ivr"]
