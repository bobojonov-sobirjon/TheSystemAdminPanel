"""Extra CMS fields for card/section copy. Merged into PAGES at import time."""


def apply(PAGES, S, F, cards):
    by = {page["slug"]: page for page in PAGES}

    def add(slug, key, title, kind, fields):
        page = by[slug]
        for section in page["sections"]:
            if section["key"] == key:
                have = {field["key"] for field in section["fields"]}
                for field in fields:
                    if field["key"] not in have:
                        section["fields"].append(field)
                return
        page["sections"].append(S(key, title, kind, fields))

    def values(items, key="value", label="label"):
        fields = []
        for i, item in enumerate(items):
            fields.append(F(f"item_{i}_{key}", f"Item {i + 1} — {key}", item[0]))
            fields.append(F(f"item_{i}_{label}", f"Item {i + 1} — {label}", item[1]))
        return fields

    def titled(items):
        return [F(f"item_{i}_title", f"Item {i + 1}", text) for i, text in enumerate(items)]

    def notes(items):
        return [F(f"item_{i}", f"Item {i + 1}", text) for i, text in enumerate(items)]

    def faqs(items, start=0):
        fields = []
        for offset, (q, a) in enumerate(items):
            i = start + offset
            fields.append(F(f"faq_{i}_q", f"FAQ {i + 1} — question", q))
            fields.append(F(f"faq_{i}_a", f"FAQ {i + 1} — answer", a, "textarea"))
        return fields

    # --- home ---
    add("home", "industries", "Industries", "cards", [
        F("item_0_title_0", "Industry 1 line 1", "Home Service"),
        F("item_0_title_1", "Industry 1 line 2", "Operations"),
        F("item_1_title_0", "Industry 2 line 1", "Logistics &"),
        F("item_1_title_1", "Industry 2 line 2", "Transportation"),
        F("item_2_title_0", "Industry 3 line 1", "E-commerce &"),
        F("item_2_title_1", "Industry 3 line 2", "Marketplaces"),
        F("item_3_title_0", "Industry 4 line 1", "Real Estate"),
        F("item_3_title_1", "Industry 4 line 2", "Support"),
        F("item_4_title_0", "Industry 5 line 1", "Healthcare"),
        F("item_4_title_1", "Industry 5 line 2", "Administration"),
        F("item_5_title_0", "Industry 6 line 1", "Education"),
        F("item_5_title_1", "Industry 6 line 2", "Support"),
        F("item_6_title_0", "Industry 7 line 1", "Agencies &"),
        F("item_6_title_1", "Industry 7 line 2", "Consulting"),
        F("item_7_title_0", "Industry 8 line 1", "IT & Software"),
        F("item_7_title_1", "Industry 8 line 2", "Development"),
        F("item_8_title_0", "Industry 9 line 1", "Finance &"),
        F("item_8_title_1", "Industry 9 line 2", "Accounting"),
        F("item_9_title_0", "Industry 10 line 1", "Customer Support"),
        F("item_9_title_1", "Industry 10 line 2", "Operations"),
        F("more_line_0", "More line 1", "More"),
        F("more_line_1", "More line 2", "Industries"),
    ])

    # --- hire-remote-talent ---
    add("hire-remote-talent", "why", "Why hire", "cards", [
        F("section_subtitle", "Section subtitle", "A clearer path to remote talent—screened, aligned, and ready to contribute.", "textarea"),
    ])
    add("hire-remote-talent", "categories", "Talent categories", "cards", [
        F("section_subtitle", "Section subtitle", "From essential support to specialized expertise.", "textarea"),
    ])
    add("hire-remote-talent", "process", "Hiring process", "steps", [
        F("section_subtitle", "Section subtitle", "Designed to deliver the right talent, right when you need it.", "textarea"),
    ])
    add("hire-remote-talent", "compare", "Compare hiring", "cards", [
        F("section_title", "Section title", "THE SYSTEM vs Traditional Hiring"),
        F("section_subtitle", "Section subtitle", "See why teams switch to a screened remote talent model.", "textarea"),
        F("system_title", "System column title", "THE SYSTEM"),
        F("traditional_title", "Traditional column title", "Traditional Hiring"),
        F("system_item_0", "System 1", "Pre-vetted, role-ready talent"),
        F("system_item_1", "System 2", "Faster hiring (7–14 days typical)"),
        F("system_item_2", "System 3", "Up to 60% cost savings"),
        F("system_item_3", "System 4", "Time-zone aligned professionals"),
        F("system_item_4", "System 5", "Dedicated matching & support"),
        F("traditional_item_0", "Traditional 1", "Unverified candidate quality"),
        F("traditional_item_1", "Traditional 2", "Hiring cycles measured in months"),
        F("traditional_item_2", "Traditional 3", "Higher sourcing and agency costs"),
        F("traditional_item_3", "Traditional 4", "Timezone and communication friction"),
        F("traditional_item_4", "Traditional 5", "Limited post-hire support"),
    ])
    add("hire-remote-talent", "pipeline", "Hiring pipeline", "steps", [
        F("section_title", "Section title", "Our proven modular pipeline"),
        F("section_subtitle", "Section subtitle", "A transparent, quality-first process that delivers exceptional talent for your team—faster and with confidence.", "textarea"),
        *cards([
            ("Talent Pool", "Curated global talent pool"),
            ("Vetting", "Rigorous screening & skills validation"),
            ("Shortlist", "Top candidates shortlisted"),
            ("Interview", "Structured interviews"),
            ("Hire", "Seamless onboarding & team integration"),
        ]),
        F("metric_0_value", "Metric 1 value", "Top 1%"),
        F("metric_0_title", "Metric 1 title", "Talent Quality"),
        F("metric_0_text", "Metric 1 text", "Pre-vetted & verified"),
        F("metric_1_value", "Metric 2 value", "7-10 days"),
        F("metric_1_title", "Metric 2 title", "Time to Shortlist"),
        F("metric_1_text", "Metric 2 text", "Faster hiring, better fit"),
        F("metric_2_value", "Metric 3 value", "96%"),
        F("metric_2_title", "Metric 3 title", "Alignment Rate"),
        F("metric_2_text", "Metric 3 text", "Skills, culture & goals"),
        F("metric_3_value", "Metric 4 value", "100%"),
        F("metric_3_title", "Metric 4 title", "Ongoing Support"),
        F("metric_3_text", "Metric 4 text", "Before, during & after hire"),
        F("note_0", "Note 1", "Quality Assurance"),
        F("note_1", "Note 2", "Secure & Confidential"),
        F("note_2", "Note 3", "Dedicated Success Manager"),
    ])
    add("hire-remote-talent", "stats", "Stats", "stats", values([
        ("10,000+", "Businesses Served"),
        ("50+", "Countries"),
        ("98%", "Client Satisfaction"),
        ("4.9/5", "Average Rating"),
    ]))

    # --- hiring-process ---
    add("hiring-process", "metrics", "Hero metrics", "stats", [
        F("item_0_label", "Metric 1 label", "Typical Time to Hire"),
        F("item_0_value", "Metric 1 value", "7–14 days"),
        F("item_0_hint", "Metric 1 hint", "From request to hire"),
        F("item_1_label", "Metric 2 label", "Interview Turnaround"),
        F("item_1_value", "Metric 2 value", "2–3 days"),
        F("item_1_hint", "Metric 2 hint", "Shortlisted candidates"),
        F("item_2_label", "Metric 3 label", "Success Guarantee"),
        F("item_2_value", "Metric 3 value", "90 days"),
        F("item_2_hint", "Metric 3 hint", "Replacement support"),
    ])
    add("hiring-process", "columns", "Process columns", "cards", [
        F("item_0_title", "Column 1 title", "What You Provide"),
        F("item_0_note", "Column 1 note", "Clear input helps us find the right fit—faster."),
        F("item_0_items_0", "Column 1 item 1", "Role requirements"),
        F("item_0_items_1", "Column 1 item 2", "Skills & experience"),
        F("item_0_items_2", "Column 1 item 3", "Tools / stack"),
        F("item_0_items_3", "Column 1 item 4", "Time zone"),
        F("item_0_items_4", "Column 1 item 5", "Compensation range"),
        F("item_1_title", "Column 2 title", "What THE SYSTEM Does"),
        F("item_1_note", "Column 2 note", "We handle the heavy lifting so you can focus on your business."),
        F("item_1_items_0", "Column 2 item 1", "Screened talent network"),
        F("item_1_items_1", "Column 2 item 2", "Skills & culture screening"),
        F("item_1_items_2", "Column 2 item 3", "Background checks"),
        F("item_1_items_3", "Column 2 item 4", "Interview coordination"),
        F("item_1_items_4", "Column 2 item 5", "Onboarding support"),
        F("item_2_title", "Column 3 title", "What You Get"),
        F("item_2_note", "Column 3 note", "The right talent. The right fit. The right results."),
        F("item_2_items_0", "Column 3 item 1", "High-quality candidates"),
        F("item_2_items_1", "Column 3 item 2", "Faster time to hire"),
        F("item_2_items_2", "Column 3 item 3", "Reduced hiring risk"),
        F("item_2_items_3", "Column 3 item 4", "Seamless onboarding"),
        F("item_2_items_4", "Column 3 item 5", "Ongoing success support"),
    ])
    add("hiring-process", "faq", "FAQ", "faq", faqs([
        ("What happens after onboarding?", "We stay involved with check-ins, performance support, and a replacement guarantee within the first 90 days."),
        ("Is there a commitment to start?", "No. Submit a request or book a call to explore fit—there is no obligation until you decide to hire."),
    ], start=3))
    add("hiring-process", "orbit", "Hiring orbit", "steps", [
        *cards([
            ("Request", "Share your role requirements and team needs."),
            ("Discovery", "We dive deep to understand your goals and ideal fit."),
            ("Screening", "We source, screen, and rigorously assess top remote talent."),
            ("Interview", "You interview pre-screened candidates we recommend."),
            ("Onboarding", "We handle offers, contracts, and a seamless start."),
            ("Success", "We ensure your hiring success with ongoing support."),
        ]),
        F("center_title", "Center title", "6 STEPS"),
        F("center_subtitle", "Center subtitle", "TO THE RIGHT HIRE"),
    ])
    add("hiring-process", "cta", "CTA", "cta", [
        F("title", "Title", "Ready to Build Your Remote Team?"),
        F("subtitle", "Subtitle", "Start your hiring journey today and get matched with exceptional remote talent.", "textarea"),
        F("btn_primary", "Primary button", "Submit a Hiring Request"),
        F("btn_secondary", "Secondary button", "Book a Free Consultation"),
    ])

    # --- quality-support ---
    add("quality-support", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "Trusted by modern businesses worldwide"),
    ])
    add("quality-support", "values", "Value icons", "cards", cards([
        ("Rigorous Screening", "Top candidates. Thoroughly assessed."),
        ("Global Standards", "Quality you can count on."),
        ("Ongoing Support", "Before, during & after you hire."),
        ("Transparent Process", "Clear, honest & built on trust."),
    ]))
    add("quality-support", "screening", "Screening", "cards", cards([
        ("Application Review", "Role fit, experience, and completeness."),
        ("Skills Assessment", "Practical tasks aligned to the function."),
        ("Interview & Evaluation", "Communication, judgment, and professionalism."),
        ("Reference & Background Check", "Verify reliability and work history."),
        ("Final Quality Review", "Only role-ready talent advances."),
    ]))
    add("quality-support", "skills", "Skills assessed", "cards", cards([
        ("Communication", "Clear, effective & professional communication."),
        ("Problem Solving", "Analytical thinking & creative solutions."),
        ("Role-Specific Skills", "Job-relevant expertise & practical ability."),
        ("English Proficiency", "Fluent, clear & confident in communication."),
        ("Professionalism", "Attitude, work ethic & accountability."),
        ("Reliability", "Dependable, consistent & trustworthy."),
        ("Tech Literacy", "Comfortable with tools & digital workflows."),
    ]))
    add("quality-support", "industries", "Industries", "cards", titled([
        "Customer Support", "Dispatch", "Admin Support", "Logistics", "Finance",
        "Healthcare Admin", "Education", "E-commerce", "CRM & Operations",
    ]))
    add("quality-support", "standards", "Standards", "cards", cards([
        ("Performance Excellence", "Consistently delivering high-quality results."),
        ("Reliability", "Dependable, on time & consistent."),
        ("Confidentiality", "Your data is safe and protected."),
        ("Ownership", "Taking initiative & owning outcomes."),
        ("Continuous Improvement", "Always learning. Always improving."),
    ]))
    add("quality-support", "lifecycle", "Lifecycle", "cards", cards([
        ("Onboarding", "Smooth start, clear alignment."),
        ("Ongoing Support", "Check-ins & quick assistance."),
        ("Performance Review", "Feedback & growth planning."),
        ("Issue Resolution", "Fast, fair & effective."),
    ]))
    add("quality-support", "guarantees", "Guarantees", "cards", cards([
        ("Replacement Guarantee", "Not the right fit? We’ll replace, fast."),
        ("Secure & Compliant", "GDPR-aligned processes and data protection."),
        ("Transparent Pricing", "No hidden fees. What you see is what you pay."),
        ("Satisfaction Commitment", "We work until you’re satisfied."),
    ]))
    add("quality-support", "expect", "What to expect", "cards", [
        F("item_0_title", "Expect 1 title", "Before You Hire"),
        F("item_0_text", "Expect 1 text", "We clarify needs, define success criteria, and match screened talent.", "textarea"),
        F("item_0_bullets_0", "Expect 1 bullet 1", "Understand your needs"),
        F("item_0_bullets_1", "Expect 1 bullet 2", "Get matched with top talent"),
        F("item_0_bullets_2", "Expect 1 bullet 3", "Review profiles & recommendations"),
        F("item_1_title", "Expect 2 title", "During Engagement"),
        F("item_1_text", "Expect 2 text", "Onboarding support, check-ins, and performance tracking when needed.", "textarea"),
        F("item_1_bullets_0", "Expect 2 bullet 1", "Onboard with confidence"),
        F("item_1_bullets_1", "Expect 2 bullet 2", "Receive ongoing support"),
        F("item_1_bullets_2", "Expect 2 bullet 3", "Track performance & results"),
        F("item_2_title", "Expect 3 title", "After You Hire"),
        F("item_2_text", "Expect 3 text", "Help scaling, replacements if required, and long-term team success.", "textarea"),
        F("item_2_bullets_0", "Expect 3 bullet 1", "Scale your team with ease"),
        F("item_2_bullets_1", "Expect 3 bullet 2", "Access continued support"),
        F("item_2_bullets_2", "Expect 3 bullet 3", "Build long-term success"),
    ])
    add("quality-support", "stats", "Stats", "stats", values([
        ("Top 3–5% Accepted", "Rigorous screening process"),
        ("25,000+ Professionals", "Across 100+ roles"),
        ("Global Talent Network", "120+ countries"),
        ("Trusted by Businesses", "Startups to enterprises"),
        ("4.9/5 Average Rating", "From clients worldwide"),
    ]))

    # --- book-a-call ---
    add("book-a-call", "benefits", "Hero benefits", "cards", cards([
        ("Expert Guidance", "Speak with specialists who understand remote hiring."),
        ("Tailored to Your Needs", "Advice shaped around your roles, tools, and goals."),
        ("No Commitment", "Explore options freely—no pressure to hire."),
    ]))
    add("book-a-call", "stats", "Call stats", "stats", values([
        ("30 or 60 min", "Call length"),
        ("2,000+", "Businesses served"),
        ("4.9/5", "Avg. client rating"),
        ("98%", "Client retention"),
    ]))
    add("book-a-call", "agenda", "Call agenda", "cards", [
        F("section_title", "Section title", "What we'll cover on the call"),
        *notes([
            "Clarify roles, coverage needs, and hiring timeline",
            "Review talent profiles and support models that fit",
            "Walk through pricing, onboarding, and next steps",
        ]),
    ])
    add("book-a-call", "trust", "Trust bar", "cards", cards([
        ("Flexible Scheduling", "Book a time that fits your calendar."),
        ("Expert Consultants", "Talk with people who place remote talent daily."),
        ("Virtual Meeting", "Join via Google Meet from anywhere."),
        ("Confidential & Secure", "Your details stay private."),
    ]))
    add("book-a-call", "help", "What we help with", "cards", [
        F("roles_title", "Roles title", "Core Hiring Needs / Skills"),
        F("industries_title", "Industries title", "Industries Served"),
    ])
    add("book-a-call", "help_roles", "Help roles", "cards", titled([
        "Customer Support", "Admin Support", "Dispatch", "CRM & Operations", "Sales", "Finance & Accounting", "Tech Support",
    ]))
    add("book-a-call", "help_industries", "Help industries", "cards", titled([
        "Home Services", "Logistics", "E-commerce", "Real Estate", "Healthcare", "Education", "Agencies",
    ]))
    add("book-a-call", "process", "What to expect", "steps", cards([
        ("Choose a Time", "Select a convenient time that works for you."),
        ("Share Your Needs", "Tell us about your team and hiring goals."),
        ("Meet Our Expert", "Join a focused consultation via Google Meet."),
        ("Get a Custom Plan", "Receive tailored recommendations and next steps."),
    ]))
    add("book-a-call", "consult", "Consultation benefits", "cards", cards([
        ("Understand Your Needs", "We map roles, capacity, and success criteria."),
        ("Explore Talent Solutions", "See which profiles and models fit your team."),
        ("See the Process", "Learn how screening, matching, and onboarding work."),
        ("Get Clear Next Steps", "Walk away with a practical hiring plan."),
    ]))
    add("book-a-call", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Let's start the conversation and explore how THE SYSTEM can help you hire with confidence.", "textarea"),
    ])

    apply_remaining(add, F, cards, titled, values, notes, faqs)


def apply_remaining(add, F, cards, titled, values, notes, faqs):
    add("candidate-journey", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "For Professionals"),
        *cards([
            ("Guided", "A structured journey from start to success."),
            ("Personalized", "Matched to roles and support that fit you."),
            ("Growth-Focused", "From your first role to long-term advancement."),
        ]),
    ])
    add("candidate-journey", "steps", "Journey steps", "steps", [
        F("start", "Start label", "START"),
        F("success", "Success label", "SUCCESS"),
        *cards([
            ("Apply", "Submit your application and share your experience."),
            ("Profile Review", "Our team reviews your profile for relevance and potential."),
            ("Matching", "We match you with the right roles and opportunities."),
            ("Training & Preparation", "Access resources and guidance to strengthen your skills and readiness."),
            ("Interviews", "Connect with clients and showcase your expertise."),
            ("Hiring", "Receive an offer and join a trusted, remote team."),
            ("Onboarding", "Get set up with tools, training, and everything you need."),
            ("Support & Growth", "Ongoing support and opportunities to grow your career."),
        ]),
    ])
    add("candidate-journey", "stats", "Stats", "stats", [
        F("item_0_category", "Stat 1 category", "Application"),
        F("item_0_label", "Stat 1 label", "Avg. review time"),
        F("item_1_category", "Stat 2 category", "Matching"),
        F("item_1_label", "Stat 2 label", "Relevant role match"),
        F("item_2_category", "Stat 3 category", "Interviews"),
        F("item_2_label", "Stat 3 label", "Interviews per hire"),
        F("item_3_category", "Stat 4 category", "Onboarding"),
        F("item_3_label", "Stat 4 label", "Smooth onboarding"),
        F("item_4_category", "Stat 5 category", "Growth"),
        F("item_4_label", "Stat 5 label", "Grow within 12 months"),
    ])
    add("candidate-journey", "milestones", "Milestones", "cards", cards([
        ("Application Submitted", "Your journey begins here."),
        ("Profile Shortlisted", "You're a great match for opportunities."),
        ("Interview Completed", "You've impressed and moved forward."),
        ("Offer Received", "Congratulations! You're in."),
        ("Successfully Onboarded", "You're ready to make an impact."),
    ]))
    add("candidate-journey", "receive", "What you receive", "cards", cards([
        ("Guidance", "Clear next steps and expert support."),
        ("Resources", "Templates, courses, and job-specific training."),
        ("Feedback", "Constructive feedback to help you improve."),
        ("Transparency", "Timely updates and clear communication."),
        ("Support", "A dedicated team with you at every step."),
    ]))
    add("candidate-journey", "trust", "Trust", "cards", cards([
        ("Trusted by Global Teams", "Screened talent for modern companies."),
        ("Career Growth", "Paths designed for long-term progress."),
        ("Remote & Flexible", "Work from anywhere with structure."),
        ("You're Not Alone", "Support at every step of the journey."),
    ]))
    add("candidate-journey", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Apply once. Get matched, prepared, and supported through every step.", "textarea"),
    ])

    add("requirements", "hero", "Hero", "hero", [
        *cards([
            ("Quality First", "High standards, better opportunities"),
            ("Fair & Transparent", "Clear criteria for every candidate"),
            ("Built for Success", "Set up right, succeed anywhere"),
            ("Clear Next Steps", "Know exactly what to prepare"),
        ]),
        F("meta_0_value", "Meta 1 value", "6"),
        F("meta_0_label", "Meta 1 label", "checklists"),
        F("meta_1_value", "Meta 2 value", "5"),
        F("meta_1_label", "Meta 2 label", "pillars"),
        F("meta_2_value", "Meta 3 value", "0"),
        F("meta_2_label", "Meta 3 label", "surprises"),
    ])
    add("requirements", "readiness", "Readiness", "cards", [
        F("section_sub", "Section subtitle", "The basics we look for before matching you to a remote role.", "textarea"),
        *cards([
            ("Device", "Reliable computer with modern specs"),
            ("Internet", "Stable, high-speed connection"),
            ("Workspace", "Quiet, ergonomic environment"),
            ("Security & Tools", "Secure setup and required software"),
            ("Communication", "Clear, professional communication"),
        ]),
    ])
    add("requirements", "blocks", "Requirement blocks", "cards", [
        F("why_label", "Why label", "Why it matters"),
        F("item_0_title", "Block 1 title", "Eligibility Checklist"),
        F("item_0_items_0", "Block 1 item 1", "18 years or older"),
        F("item_0_items_1", "Block 1 item 2", "Right to work in your country"),
        F("item_0_items_2", "Block 1 item 3", "Professional attitude and integrity"),
        F("item_0_why", "Block 1 why", "Ensures we work together with trust, compliance, and professionalism from the start.", "textarea"),
        F("item_1_title", "Block 2 title", "Language Expectations"),
        F("item_1_items_0", "Block 2 item 1", "Fluent in English (written and spoken)"),
        F("item_1_items_1", "Block 2 item 2", "Strong grammar and vocabulary"),
        F("item_1_items_2", "Block 2 item 3", "Confident in written communication"),
        F("item_1_why", "Block 2 why", "Clear communication drives better teamwork, smoother handoffs, and stronger client satisfaction.", "textarea"),
        F("item_2_title", "Block 3 title", "Equipment & Internet"),
        F("item_2_items_0", "Block 3 item 1", "Computer or laptop (Windows 10+ or macOS 10.15+)"),
        F("item_2_items_1", "Block 3 item 2", "Minimum 8GB RAM (16GB preferred)"),
        F("item_2_items_2", "Block 3 item 3", "Stable internet (min. 10 Mbps download)"),
        F("item_2_why", "Block 3 why", "Reliable tech helps you stay productive, avoid downtime, and deliver consistent results every day.", "textarea"),
        F("item_3_title", "Block 4 title", "Work-Readiness Standards"),
        F("item_3_items_0", "Block 4 item 1", "Strong time management"),
        F("item_3_items_1", "Block 4 item 2", "Proactive, self-motivated, accountable"),
        F("item_3_items_2", "Block 4 item 3", "Committed to ongoing learning"),
        F("item_3_why", "Block 4 why", "A ready mindset leads to growth, reliability, and long-term career success with remote teams.", "textarea"),
        F("item_4_title", "Block 5 title", "Profile Setup Checklist"),
        F("item_4_items_0", "Block 5 item 1", "Professional profile photo"),
        F("item_4_items_1", "Block 5 item 2", "Compelling headline and summary"),
        F("item_4_items_2", "Block 5 item 3", "Portfolio or work samples (if applicable)"),
        F("item_4_why", "Block 5 why", "A complete profile helps clients find you faster and trust your expertise with confidence.", "textarea"),
        F("item_5_title", "Block 6 title", "Application Tips"),
        F("item_5_items_0", "Block 6 item 1", "Tailor your experience to the role"),
        F("item_5_items_1", "Block 6 item 2", "Highlight measurable results"),
        F("item_5_items_2", "Block 6 item 3", "Proofread before submitting"),
        F("item_5_why", "Block 6 why", "Strong applications get noticed in review, stand out clearly, and open more career doors.", "textarea"),
    ])
    add("requirements", "trust", "Trust", "cards", cards([
        ("Trusted by Professionals", "Join a global community of high-performing talent."),
        ("Quality Opportunities", "Access pre-vetted, high-quality remote job opportunities."),
        ("Grow Your Career", "Continuous learning and career advancement."),
        ("Work from Anywhere", "Build a fulfilling career on your terms."),
    ]))
    add("requirements", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "If you meet the basics, apply now and we’ll help you get role-ready.", "textarea"),
    ])

    add("career-support", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "For Professionals"),
        F("free_label", "Free label", "Free"),
        F("notice_title", "Notice title", "Included for every candidate"),
        F("notice_text", "Notice text", "Training, CV help, and interview prep at no cost.", "textarea"),
        F("item_0_title", "Point 1", "Training"),
        F("item_1_title", "Point 2", "CV Support"),
        F("item_2_title", "Point 3", "Interview Prep"),
        F("item_3_title", "Point 4", "Mentorship"),
    ])
    add("career-support", "programs", "Programs", "cards", [
        F("section_sub", "Section subtitle", "Practical support designed to get you hired — and help you grow.", "textarea"),
        F("included_sub", "Included subtitle", "Every candidate receives these essentials.", "textarea"),
        F("progress_sub", "Progress subtitle", "A simple path from preparation to placement.", "textarea"),
        *cards([
            ("Training Tracks", "Build in-demand skills."),
            ("Resume & CV Help", "Create a resume that stands out."),
            ("Interview Preparation", "Practice and prepare with confidence."),
            ("Communication Improvement", "Enhance clarity and impact."),
            ("Profile Optimization", "Strengthen your professional presence."),
            ("Ongoing Mentorship", "Stay on track with expert guidance."),
        ]),
    ])
    add("career-support", "included", "Included", "cards", cards([
        ("Personalized Feedback", "One-on-one review of your CV, profile, and interview performance."),
        ("Practical Resources", "Access templates, checklists, scripts, and job-readiness materials."),
        ("Flexible Learning Path", "Support tailored to your goals, experience, and target role."),
        ("Ongoing Career Guidance", "Step-by-step mentorship before and after you land your role."),
    ]))
    add("career-support", "process", "Progress", "steps", cards([
        ("Learn & Build", "Gain in-demand skills through expert training."),
        ("Polish Your Profile", "Optimize your CV and online presence."),
        ("Prepare & Practice", "Sharpen your interview and communication skills."),
        ("Apply with Confidence", "Access remote job leads and apply strategically."),
        ("Land Your Role", "Ace interviews and secure the right role."),
        ("Grow & Thrive", "Get mentorship and keep advancing your career."),
    ]))
    add("career-support", "values", "Values", "cards", cards([
        ("Industry-Aligned", "Programs designed with real industry needs."),
        ("Practical", "Real projects for real practice and outcomes."),
        ("Personalized", "Tailored feedback and support for your goals."),
        ("Growth-Focused", "Long-term mentorship to help you scale."),
    ]))
    add("career-support", "trust", "Trust", "cards", cards([
        ("Expert Guidance", "Learn from industry professionals."),
        ("Proven Results", "Join a community of successful professionals."),
        ("Personalized Support", "Aligned to your goals and experience."),
        ("Continuous Growth", "Resources and mentoring for long-term success."),
    ]))
    add("career-support", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Get trained, prepared, and matched — at no cost to you.", "textarea"),
    ])

    add("candidate-faq", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "For Professionals"),
    ])
    add("candidate-faq", "banner", "Banner", "cards", [
        F("title", "Title", "Everything you need to know before you apply"),
        F("text", "Text", "Process, training, timelines, and support — answered in one place.", "textarea"),
    ])
    add("candidate-faq", "quick", "Quick answers", "cards", [
        F("item_4_title", "Quick 5 question", "How do I prepare for interviews?"),
        F("item_4_text", "Quick 5 answer", "Interview?"),
        F("item_5_title", "Quick 6 question", "Need help?"),
        F("item_5_text", "Quick 6 answer", "Support is free"),
    ])
    add("candidate-faq", "faq", "FAQ list", "faq", [
        F("section_sub", "Section subtitle", "Tap a question to see the full answer.", "textarea"),
        F("empty", "Empty state", "No questions match your search.", "textarea"),
        *faqs([
            ("What are the basic requirements?", "A reliable device, stable internet, clear English, and a complete profile. Full details are on the Requirements page."),
            ("How long does the process take?", "Profile review usually takes 24–48 hours. Matching and interviews depend on role demand and your readiness."),
            ("Do you help with interview preparation?", "Yes. You get coaching, practice prompts, and feedback so you can interview with confidence."),
            ("What kind of training will I receive?", "Role-focused tracks, communication practice, tools training, and career lab support—aligned to real remote jobs."),
        ], start=2),
    ])
    add("candidate-faq", "flow", "Support flow", "steps", cards([
        ("Ask", "Find answers to common questions or reach out."),
        ("Learn", "Access free training and resources tailored to you."),
        ("Prepare", "Build confidence and get interview-ready."),
        ("Get Support", "Our team is here to help you succeed—free."),
    ]))
    add("candidate-faq", "help", "Help needs", "cards", [
        F("section_title", "Section title", "Still need help?"),
        F("included_label", "Included label", "Included"),
        F("item_0_title", "Help 1 title", "Application"),
        F("item_0_text", "Help 1 text", "Profile setup and first submission help."),
        F("item_0_note", "Help 1 note", "Most common"),
        F("item_1_title", "Help 2 title", "Training"),
        F("item_1_text", "Help 2 text", "Skills and readiness before interviews."),
        F("item_1_note", "Help 2 note", "High impact"),
        F("item_2_title", "Help 3 title", "Interview Readiness"),
        F("item_2_text", "Help 3 text", "Practice answers and presence."),
        F("item_2_note", "Help 3 note", "Confidence boost"),
        F("item_3_title", "Help 4 title", "Support"),
        F("item_3_text", "Help 4 text", "Questions answered throughout the journey."),
        F("item_3_note", "Help 4 note", "Ongoing help"),
    ])
    add("candidate-faq", "trust", "Trust", "cards", cards([
        ("Trusted by Professionals Worldwide", "A clear process candidates rely on."),
        ("Transparent Process & Fair Opportunities", "No surprises. No hidden fees."),
        ("Training for Growth & Success", "Prepare free. Grow with structure."),
        ("Secure & Ethical Recruitment", "Your data and journey stay protected."),
    ]))
    add("candidate-faq", "graphic", "Hero graphic", "cards", titled([
        "Apply", "Review", "Train", "Match", "Interview", "Hired",
    ]))
    add("candidate-faq", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "If you still have a question, our team is ready to help.", "textarea"),
        F("hours", "Hours", "We typically reply within one business day."),
    ])

    # --- academy-overview ---
    add("academy-overview", "trust", "Trust", "cards", cards([
        ("100% Free", "No hidden fees"),
        ("Self-Paced", "Learn anytime"),
        ("Certificate", "On completion"),
    ]))
    add("academy-overview", "path", "Learning path", "cards", [
        F("item_0_title", "Item 1 — title", "LEARN"),
        F("item_0_subtitle", "Item 1 — subtitle", "Build a strong foundation"),
        F("item_0_text", "Item 1 — text", "Master core concepts through guided lessons and clear explanations.", "textarea"),
        F("item_0_tag", "Item 1 — tag", "Foundation"),
        F("item_0_meta", "Item 1 — meta", "20+ Lessons"),
        F("item_1_title", "Item 2 — title", "PRACTICE"),
        F("item_1_subtitle", "Item 2 — subtitle", "Apply your knowledge"),
        F("item_1_text", "Item 2 — text", "Reinforce skills with exercises, quizzes, and real scenarios.", "textarea"),
        F("item_1_tag", "Item 2 — tag", "Skill Building"),
        F("item_1_meta", "Item 2 — meta", "40+ Exercises"),
        F("item_2_title", "Item 3 — title", "BUILD"),
        F("item_2_subtitle", "Item 3 — subtitle", "Create real-world value"),
        F("item_2_text", "Item 3 — text", "Complete projects that mirror remote work deliverables.", "textarea"),
        F("item_2_tag", "Item 3 — tag", "Projects"),
        F("item_2_meta", "Item 3 — meta", "10+ Projects"),
        F("item_3_title", "Item 4 — title", "ADVANCE"),
        F("item_3_subtitle", "Item 4 — subtitle", "Grow your career"),
        F("item_3_text", "Item 4 — text", "Track progress, earn certificates, and unlock new opportunities.", "textarea"),
        F("item_3_tag", "Item 4 — tag", "Career Growth"),
        F("item_3_meta", "Item 4 — meta", "Certifications"),
    ])
    add("academy-overview", "progress", "Progress", "cards", [
        F("section_title", "Section title", "Your Progress"),
        F("percent", "Percent", "75%"),
        F("complete", "Complete", "Complete"),
        F("item_0_label", "Item 1", "Lessons"),
        F("item_1_label", "Item 2", "Quizzes"),
        F("item_2_label", "Item 3", "Projects"),
        F("item_3_label", "Item 4", "Milestones"),
    ])
    add("academy-overview", "stats", "Stats", "stats", [
        F("section_title", "Section title", "Your Journey, Your Future"),
        F("section_sub", "Section subtitle", "Every step forward brings you closer to your goals.", "textarea"),
        *values([
            ("26", "Badges Earned"),
            ("12", "Projects Completed"),
            ("8", "Certificates Earned"),
        ]),
    ])
    add("academy-overview", "why", "Why learn", "cards", cards([
        ("100% Free Learning", "All academy content is completely free. No hidden fees, ever."),
        ("Real-World Relevance", "Curriculum built around real remote roles and in-demand skills."),
        ("Flexible Study", "Self-paced lessons you can study on your schedule, anytime, anywhere."),
        ("Career Growth", "Build confidence, earn certificates, and advance your career."),
    ]))
    add("academy-overview", "explore", "Explore", "cards", [
        F("section_sub", "Section subtitle", "Master essential skills across key areas of remote work.", "textarea"),
        *cards([
            ("Remote Work Essentials", "Tools, habits, and best practices for remote professionals."),
            ("Communication Skills", "English, business writing, client communication, and collaboration."),
            ("Operations & CRM", "Systems, workflow, automation, and CRM fundamentals."),
            ("Career Lab", "CV, interview prep, profile optimization, and career guidance."),
        ]),
    ])
    add("academy-overview", "journey", "Journey", "steps", [
        F("section_sub", "Section subtitle", "A clear path to build skills and achieve your goals.", "textarea"),
        *cards([
            ("Choose a Topic", "Browse academy areas and pick what you want to learn."),
            ("Learn & Understand", "Watch lessons, read guides, and complete knowledge checks."),
            ("Practice & Apply", "Work on activities and projects to strengthen your skills."),
            ("Track Progress", "See your progress, earn certificates, and stay motivated."),
            ("Advance Your Career", "Use your skills, build confidence, and unlock new opportunities."),
        ]),
    ])
    add("academy-overview", "expect", "What you can expect", "cards", cards([
        ("Guided Learning", "Clear lessons that break down complex topics into simple steps."),
        ("Practical Assignments", "Hands-on tasks and real scenarios to apply what you learn."),
        ("Skill Application", "Build job-ready skills you can use immediately in real work."),
        ("Outcome-Focused Growth", "Develop confidence, achieve goals, and grow your career."),
    ]))
    add("academy-overview", "cta", "CTA", "cta", [
        F("title", "Title", "Everything in the Academy is 100% Free of Charge"),
        F("subtitle", "Subtitle", "Unlimited access to all courses, resources, and learning paths. No subscriptions. No hidden fees. Just your commitment to learn.", "textarea"),
    ])

    # --- remote-work-essentials ---
    add("remote-work-essentials", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "Academy Track"),
        F("title_line1", "Title line 1", "Remote Work"),
        F("title_line2", "Title line 2", "Essentials"),
        F("lead", "Lead", "From focus systems to secure practices: a clear foundation for thriving in distributed teams, async communication, and global opportunities.", "textarea"),
        F("free_title", "Free title", "100% Free Learning"),
        F("free_text", "Free text", "All academy content is completely free. No hidden fees. No subscriptions.", "textarea"),
        *cards([
            ("Focus", "Create strong habits, manage your time, and protect deep work from anywhere."),
            ("Collaborate", "Communicate clearly, sync with teams, and deliver together across time zones."),
            ("Secure", "Protect your data, devices, and privacy with remote-ready best practices."),
            ("Thrive", "Grow, adapt, and excel — building a remote career that lasts."),
        ]),
    ])
    add("remote-work-essentials", "proof", "Proof", "cards", cards([
        ("100% Free", "No fees ever"),
        ("Anywhere Ready", "Work from any place"),
        ("Practical Skills", "Use from day one"),
    ]))
    add("remote-work-essentials", "why", "Why this matters", "cards", cards([
        ("Work Smarter", "Build systems that help you save time and reduce stress."),
        ("Stay Connected", "Communicate with clarity and build strong relationships."),
        ("Deliver Impact", "Focus on outcomes and create real value from anywhere."),
        ("Future Ready", "Develop skills that open doors to more opportunities."),
    ]))
    add("remote-work-essentials", "inside", "Inside", "cards", cards([
        ("Essential Tools", "Master the core apps and platforms used in remote teams."),
        ("Daily Habits", "Build routines that protect focus, energy, and consistency."),
        ("Best Practices", "Learn proven patterns for remote professionalism and delivery."),
        ("Communication", "Write and speak with clarity across async and live channels."),
        ("Productivity", "Prioritize work, manage time, and avoid remote burnout traps."),
        ("Organization", "Keep tasks, files, and workflows tidy so nothing slips."),
    ]))
    add("remote-work-essentials", "journey", "Journey", "steps", [
        F("section_sub", "Section subtitle", "A simple path to build skills and excel in remote work.", "textarea"),
        *cards([
            ("Explore", "Browse lessons and discover what remote work requires."),
            ("Learn", "Watch practical lessons built for real remote roles."),
            ("Practice", "Apply concepts with exercises and scenarios."),
            ("Implement", "Use skills in your daily work and routines."),
            ("Level Up", "Reflect, improve, and grow with confidence."),
        ]),
    ])
    add("remote-work-essentials", "features", "Features", "cards", cards([
        ("Flexible Pace", "Learn when it fits your schedule."),
        ("Real-World Practice", "Exercises that mirror remote work."),
        ("Remote Ready", "Skills employers expect from day one."),
        ("100% Free", "Unlimited access—no fees, ever."),
    ]))
    add("remote-work-essentials", "content", "Content", "cards", [
        F("why_sub", "Why subtitle", "Remote work is the future. The right skills make all the difference.", "textarea"),
        F("inside_sub", "Inside subtitle", "Practical lessons and tools to help you thrive in any remote environment.", "textarea"),
    ])
    add("remote-work-essentials", "cta", "CTA", "cta", [
        F("title", "Title", "Everything in this Academy is 100% Free."),
        F("subtitle", "Subtitle", "Unlimited access to all lessons, resources, and learning paths. No subscriptions. No hidden fees.", "textarea"),
    ])

    # --- communication-skills ---
    add("communication-skills", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "Academy Track"),
        F("title_line1", "Title line 1", "Communication"),
        F("title_line2", "Title line 2", "Skills"),
        F("lead", "Lead", "From polished emails to stronger client conversations — learn practical frameworks you can use immediately in remote work.", "textarea"),
        F("free_title", "Free title", "100% Free Training"),
        F("free_text", "Free text", "All academy content and services are completely free. No subscriptions. No hidden fees.", "textarea"),
    ])
    add("communication-skills", "benefits", "Benefits", "cards", cards([
        ("Clear Writing", "Write with clarity and make every message count in emails, chats, and docs."),
        ("Stronger Conversations", "Communicate with empathy, confidence, and purpose in live and async work."),
        ("Better Client Experience", "Build trust and deliver a polished experience in every client interaction."),
        ("More Confidence", "Express ideas clearly, lead discussions, and sound professional every day."),
    ]))
    add("communication-skills", "proof", "Proof", "cards", cards([
        ("100% Free", "Forever"),
        ("Practice-First", "Real scenarios"),
        ("Career Ready", "Workplace English"),
    ]))
    add("communication-skills", "tracks", "Tracks", "cards", [
        F("section_sub", "Section subtitle", "Four practical tracks to strengthen how you write, speak, and listen at work.", "textarea"),
        *cards([
            ("Business Writing", "Write clear, concise, and professional messages that make an impact."),
            ("Client Communication", "Build trust and rapport through effective and respectful communication."),
            ("Email Etiquette", "Use proper email tone, structure, and etiquette in every interaction."),
            ("Active Listening", "Understand better, respond thoughtfully, and foster collaboration."),
        ]),
    ])
    add("communication-skills", "content", "Content", "cards", [
        F("modules_sub", "Modules subtitle", "Focused lessons you can start anytime—free and self-paced.", "textarea"),
        *cards([
            ("Professional Vocabulary", "Build language that sounds clear, credible, and workplace-ready."),
            ("Tone & Etiquette", "Choose the right tone for every channel and situation."),
            ("Presentations", "Present ideas with structure, confidence, and impact."),
            ("Written Clarity", "Tighten writing so messages are easy to read and act on."),
            ("Feedback & Responses", "Give and receive feedback with professionalism."),
            ("Everyday Workplace English", "Handle common workplace conversations with ease."),
        ]),
    ])
    add("communication-skills", "journey", "Journey", "steps", [
        F("section_sub", "Section subtitle", "A simple cycle from understanding to continuous improvement.", "textarea"),
        *cards([
            ("Understand", "Learn key concepts through simple, practical lessons."),
            ("Practice", "Try exercises and real-life scenarios to build skills."),
            ("Apply", "Use what you learn in everyday work conversations."),
            ("Get Feedback", "Review your progress with insights and suggestions."),
            ("Improve", "Refine your skills and communicate with confidence."),
        ]),
    ])
    add("communication-skills", "gain", "What you gain", "cards", cards([
        ("Clarity", "Express ideas clearly and avoid confusion."),
        ("Confidence", "Communicate with self-assurance in any situation."),
        ("Professionalism", "Build credibility and represent yourself with impact."),
        ("Career Readiness", "Strengthen skills that support growth and new opportunities."),
    ]))
    add("communication-skills", "cta", "CTA", "cta", [
        F("title", "Title", "All Communication Skills content is 100% free"),
        F("subtitle", "Subtitle", "Unlimited access to all lessons, practice exercises, and resources. No subscriptions. No hidden fees. Just your commitment to learn.", "textarea"),
    ])

    # --- operations-crm ---
    add("operations-crm", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "Academy Track"),
        F("free_title", "Free title", "100% Free Learning"),
        F("free_text", "Free text", "All academy content is completely free. No hidden fees, ever.", "textarea"),
    ])
    add("operations-crm", "why", "Why it matters", "cards", cards([
        ("Streamline Operations", "Learn proven systems that reduce chaos and improve daily efficiency."),
        ("Stronger Collaboration", "Coordinate tasks and teams effectively to keep everyone aligned and accountable."),
        ("Data-Driven Decisions", "Use reports and insights to track performance and make smarter business choices."),
        ("Career Advancement", "Build in-demand skills that open doors to remote opportunities."),
    ]))
    add("operations-crm", "inside", "Inside the academy", "cards", cards([
        ("Workflow Management", "Design clear processes that keep work moving without bottlenecks."),
        ("CRM Systems", "Organize contacts, pipelines, and customer data with confidence."),
        ("Task Management", "Prioritize work, assign ownership, and track delivery."),
        ("Data Organization", "Keep records clean, searchable, and useful for decisions."),
        ("Team Coordination", "Align people, handoffs, and accountability across remote teams."),
        ("Reporting & Analytics", "Turn operational data into insights that drive improvement."),
    ]))
    add("operations-crm", "journey", "Journey", "steps", [
        F("section_sub", "Section subtitle", "A practical path to operations mastery.", "textarea"),
        *cards([
            ("Learn", "Build foundational knowledge with clear, practical lessons."),
            ("Practice", "Apply what you learn with hands-on exercises and real examples."),
            ("Apply", "Implement workflows and tools in real-world scenarios."),
            ("Optimize", "Refine processes, use data, and improve operational efficiency."),
            ("Grow", "Advance your skills, take on bigger roles, and grow your career."),
        ]),
    ])
    add("operations-crm", "features", "Features", "cards", cards([
        ("Structured Learning", "Step-by-step curriculum designed for real results."),
        ("Real Tools & Workflows", "Learn industry-standard tools and proven workflows."),
        ("Career Ready", "Build job-ready skills that employers value."),
        ("100% Free Access", "Unlimited access to all lessons, forever."),
    ]))
    add("operations-crm", "content", "Content", "cards", [
        F("inside_sub", "Inside subtitle", "Six numbered modules covering the core of operations and CRM mastery.", "textarea"),
    ])
    add("operations-crm", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Unlimited access to all lessons, resources, and learning paths. No subscriptions. No hidden fees. Just your commitment to learn.", "textarea"),
    ])

    # --- career-lab ---
    add("career-lab", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "Academy Track"),
        F("lead", "Lead", "From first draft to final interview: a clear path that helps you present your strengths, sound confident, and land roles that match your goals.", "textarea"),
        F("free_title", "Free title", "100% Free Learning"),
        F("free_text", "Free text", "All Career Lab content is 100% free of charge. No hidden fees. No subscriptions.", "textarea"),
        *cards([
            ("CV Improvement", "Create a professional CV that highlights your value and gets noticed by employers."),
            ("Interview Preparation", "Master common questions and techniques to ace remote interviews with confidence."),
            ("Profile Optimization", "Optimize LinkedIn and other profiles to attract the right remote opportunities."),
            ("Career Growth", "Build the skills, confidence, and strategy to grow your remote career long-term."),
        ]),
    ])
    add("career-lab", "proof", "Proof", "cards", cards([
        ("100% Free", "No fees ever"),
        ("Job-Ready", "CV to hire path"),
        ("Remote Focus", "Global roles"),
    ]))
    add("career-lab", "learn", "What you'll learn", "cards", cards([
        ("CV & Resume Building", "Structure, format, and write a CV that showcases your strengths."),
        ("Interview Skills", "Prepare for behavioral, technical, and situational interviews."),
        ("LinkedIn Optimization", "Optimize your profile to attract recruiters and opportunities."),
        ("Job Search Strategies", "Find remote jobs, build networks, and track opportunities."),
        ("Portfolio & Personal Brand", "Showcase your work and build a personal brand that stands out."),
        ("Career Development", "Set goals, build skills, and grow your career with confidence."),
    ]))
    add("career-lab", "path", "Path", "steps", cards([
        ("Prepare", "Learn the essentials, build your CV, and optimize your profiles."),
        ("Refine", "Improve your skills, get feedback, and tailor your materials."),
        ("Practice", "Practice interviews, test your pitches, and build confidence."),
        ("Get Hired", "Apply smartly, stand out, and land your remote job."),
    ]))
    add("career-lab", "content", "Content", "cards", [
        F("learn_sub", "Learn subtitle", "Practical lessons and tools to help you stand out and land remote roles.", "textarea"),
        F("path_sub", "Path subtitle", "Follow this simple roadmap to become job-ready and land your dream remote role.", "textarea"),
    ])
    add("career-lab", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Unlimited access to all lessons, tools, and resources in Career Lab. No subscription. No hidden fees.", "textarea"),
    ])

    # --- about ---
    add("about", "serve", "Who we serve", "cards", [
        F("section_text", "Section text", "We empower professionals and support businesses in the remote economy.", "textarea"),
        *cards([
            ("Professionals", "Access remote opportunities, training, and career support."),
            ("Employers", "Find, hire, and retain high-quality remote talent."),
            ("Partners", "Collaborate with training providers and talent networks."),
            ("Communities", "Contribute to a growing global remote work ecosystem."),
        ]),
    ])
    add("about", "mission", "Mission & framework", "cards", [
        F("mission_text", "Mission text", "We exist to unlock remote careers and help businesses hire with clarity. Through free training, careful matching, and continuous support, we turn potential into progress.", "textarea"),
        F("framework_text", "Framework text", "A clear path from talent development to lasting impact.", "textarea"),
        *cards([
            ("Empower Talent", "Develop people first."),
            ("Build Readiness", "Train for real roles."),
            ("Enable Opportunities", "Open global doors."),
            ("Deliver Success", "Support every placement."),
            ("Create Impact", "Grow lasting outcomes."),
        ]),
    ])
    add("about", "offer", "What we offer", "cards", cards([
        ("Skills Training", "Practical, in-demand training to build job-ready skills."),
        ("Talent Matching", "We match the right professionals with the right opportunities."),
        ("Remote Job Access", "Access vetted remote opportunities from global companies."),
        ("Business Support", "End-to-end support to help businesses hire and scale remotely."),
        ("Career Growth", "Resources and guidance to help professionals grow and advance."),
        ("Ongoing Support", "Continuous support before, during, and after placement."),
    ]))
    add("about", "values", "Values", "cards", [
        F("section_text", "Section text", "The principles that guide every match, every conversation, and every outcome.", "textarea"),
        *cards([
            ("Trust", "We earn confidence through consistency."),
            ("Transparency", "Clear expectations at every step."),
            ("Quality", "High standards for talent and service."),
            ("Long-term Impact", "Careers and teams that keep growing."),
        ]),
    ])
    add("about", "benefits", "Benefits", "cards", [
        F("section_title", "Section title", "Benefits for Professionals and Businesses"),
        F("item_0_title", "Item 1 — title", "For Professionals"),
        F("item_0_items_0", "Item 1 item 1", "Access global remote job opportunities"),
        F("item_0_items_1", "Item 1 item 2", "Build in-demand skills and certifications"),
        F("item_0_items_2", "Item 1 item 3", "Receive ongoing career support"),
        F("item_0_items_3", "Item 1 item 4", "Achieve financial freedom and flexibility"),
        F("item_1_title", "Item 2 — title", "For Businesses"),
        F("item_1_items_0", "Item 2 item 1", "Access pre-vetted, job-ready talent"),
        F("item_1_items_1", "Item 2 item 2", "Reduce hiring time and cost"),
        F("item_1_items_2", "Item 2 item 3", "Scale your team with confidence"),
        F("item_1_items_3", "Item 2 item 4", "Increase productivity and retention"),
    ])
    add("about", "process", "Process", "steps", [
        F("section_title", "Section title", "A Simple Process"),
        F("section_text", "Section text", "From joining to growing—clear steps for lasting results.", "textarea"),
        *cards([
            ("Join", "Create your profile and tell us about your skills and goals."),
            ("Learn", "Build remote-ready skills through guided academy training."),
            ("Get Matched", "Connect with roles that fit your strengths and ambitions."),
            ("Start & Succeed", "Begin with confidence through onboarding and support."),
            ("Grow", "Advance your career and unlock long-term growth opportunities."),
        ]),
    ])
    add("about", "missionStats", "Mission stats", "stats", [
        F("item_0_label", "Item 1", "Professionals Empowered"),
        F("item_1_label", "Item 2", "Businesses Supported"),
        F("item_2_label", "Item 3", "Countries Reached"),
    ])
    add("about", "cta", "CTA", "cta", [
        F("title", "Title", "Together, we are building a stronger remote future—one opportunity at a time."),
    ])

    # --- why-uzbekistan ---
    add("why-uzbekistan", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "Global talent. Limitless potential."),
    ])
    add("why-uzbekistan", "trustBar", "Trust bar", "cards", cards([
        ("Trusted & Reliable", "Consistent delivery and clear standards."),
        ("High Quality Talent", "Skilled professionals ready for remote work."),
        ("Global Mindset", "Aligned with international teams."),
        ("Built for Long-Term Success", "Partnerships that grow over time."),
    ]))
    add("why-uzbekistan", "advantages", "Advantages", "cards", cards([
        ("Strong Talent Potential", "A growing pool of educated, motivated professionals."),
        ("Multilingual Communication", "Clear English and strong collaboration skills."),
        ("Remote Work Ready", "Comfortable with tools, async work, and digital workflows."),
        ("Cost Efficiency", "High-quality output with meaningful cost advantage."),
        ("Adaptability & Resilience", "Quick learners who thrive in changing environments."),
        ("Growth Mindset", "Curious professionals invested in continuous improvement."),
    ]))
    add("why-uzbekistan", "roadmap", "Roadmap", "steps", cards([
        ("Education & Foundations", "Strong academic background and continuous learning culture build a solid foundation."),
        ("Digital Skills & Tools", "Practical readiness for modern remote tools, workflows, and collaboration."),
        ("Mindset & Work Ethic", "Ownership, reliability, and professionalism that partners can depend on."),
        ("Cultural Fit & Communication", "Clear, respectful collaboration that works across cultures and time zones."),
        ("Global Impact & Growth", "Talent that helps teams scale worldwide with lasting performance."),
    ]))
    add("why-uzbekistan", "advantageFlow", "Advantage flow", "steps", cards([
        ("We Attract Top Talent", "Source motivated professionals ready for remote careers."),
        ("We Assess & Validate", "Screen for skills, mindset, and role readiness."),
        ("We Match Smartly", "Connect the right people to the right opportunities."),
        ("You Build With Confidence", "Hire with clarity, support, and clear expectations."),
        ("We Grow Together", "Partner for lasting performance and mutual success."),
    ]))
    add("why-uzbekistan", "stats", "Stats", "stats", cards([
        ("Client Retention Rate", "Companies stay and grow with us."),
        ("Cost Advantage", "Save without sacrificing quality."),
        ("Average Match Time", "Faster paths from request to candidates."),
        ("Talents Placed", "Professionals matched into real roles."),
        ("Countries Served", "Teams collaborating across borders."),
    ]))
    add("why-uzbekistan", "content", "Content", "cards", [
        F("advantage_text", "Advantage text", "What makes Uzbekistan talent a smart choice for global teams.", "textarea"),
        F("roadmap_text", "Roadmap text", "A clear progression from foundations to global impact.", "textarea"),
        F("ours_text", "Ours text", "How we turn Uzbekistan talent into reliable team outcomes.", "textarea"),
    ])
    add("why-uzbekistan", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Build your global team with confidence.", "textarea"),
    ])

    # --- trust-standards ---
    add("trust-standards", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "About THE SYSTEM"),
        F("tagline", "Tagline", "Quality, transparency, and ethics"),
        F("lead", "Lead", "From careful screening to ongoing support after hire: a transparent process that protects people, protects outcomes, and builds lasting partnerships on both sides.", "textarea"),
    ])
    add("trust-standards", "heroProof", "Hero proof", "cards", cards([
        ("Quality First", "Vetted every step"),
        ("Clear Ethics", "Fair for all sides"),
        ("Long-term Trust", "Support after hire"),
    ]))
    add("trust-standards", "heroPillars", "Hero pillars", "cards", cards([
        ("Quality Control", "Every match is checked against clear skill, delivery, and professionalism standards."),
        ("Integrity", "Honest communication and transparent criteria—no guesswork, no hidden steps."),
        ("Security", "Careful handling of people, data, and process so both sides can move with confidence."),
        ("Professional Standards", "Respect, reliability, and ownership in every conversation, placement, and follow-up."),
    ]))
    add("trust-standards", "standards", "Standards", "cards", cards([
        ("Quality", "High expectations for skills, delivery, and professionalism."),
        ("Transparency", "Clear criteria, honest communication, and visible process."),
        ("Professionalism", "Respect, reliability, and ownership in every interaction."),
        ("Communication", "Clear updates and responsive collaboration."),
        ("Reliability", "Consistent performance you can plan around."),
        ("Ethical Conduct", "Fair practices for talent, clients, and partners."),
    ]))
    add("trust-standards", "trustProcess", "Trust process", "steps", cards([
        ("Screening", "We carefully evaluate profiles, skills, readiness, and cultural fit before every match."),
        ("Preparation", "We equip talent with training, clear expectations, and role-ready preparation."),
        ("Matching", "We connect the right people to the right roles with precision and care."),
        ("Support", "We stay present after placement to protect quality and long-term success."),
    ]))
    add("trust-standards", "businessValue", "Value for businesses", "cards", cards([
        ("Access to Vetted Talent", "Skilled professionals carefully assessed for excellence."),
        ("Operational Clarity", "Clear updates and communication at every step."),
        ("Proven Processes", "Efficient systems delivering consistent results."),
        ("Measurable Impact", "Solutions that drive performance and growth."),
    ]))
    add("trust-standards", "proValue", "Value for professionals", "cards", cards([
        ("Fair Opportunities", "Equal access based on potential and dedication."),
        ("Growth & Resources", "Guidance and tools to support your journey."),
        ("Clear Expectations", "Transparency on roles, feedback, and outcomes."),
        ("Respect & Recognition", "Your time, skills, and contributions are valued."),
    ]))
    add("trust-standards", "framework", "Trust framework", "cards", cards([
        ("Standards", "We set clear expectations and uphold them."),
        ("Partnerships", "We build lasting relationships rooted in trust."),
        ("Processes", "We design and refine systems that ensure quality."),
        ("People", "We prioritize people, respect, and shared purpose."),
    ]))
    add("trust-standards", "maintain", "How we maintain trust", "cards", cards([
        ("Open Communication", "We share information honestly and proactively with every stakeholder."),
        ("Quality Assurance", "Rigorous reviews and evaluations ensure consistent excellence."),
        ("Continuous Improvement", "We learn, adapt, and raise the bar every single day."),
        ("Long-Term Relationships", "We invest in partnerships that create lasting mutual value."),
    ]))
    add("trust-standards", "content", "Content", "cards", [
        F("standards_text", "Standards text", "The principles that guide every decision and action at THE SYSTEM.", "textarea"),
        F("built_text", "Built text", "A thoughtful process designed to connect the right people with the right opportunities.", "textarea"),
        F("business_title", "Business title", "Value for Businesses"),
        F("pro_title", "Professionals title", "Value for Professionals"),
        F("framework_text", "Framework text", "Four pillars that reinforce trust in every relationship we build.", "textarea"),
        F("maintain_title", "Maintain title", "How We Maintain Trust"),
        F("maintain_text", "Maintain text", "Four practices that keep quality, clarity, and partnership strong over time.", "textarea"),
    ])
    add("trust-standards", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Explore our standards or get in touch with our team.", "textarea"),
    ])

    # --- contact ---
    add("contact", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "We're here for you"),
        F("tagline", "Tagline", "Let's connect and find the right solution."),
    ])
    add("contact", "methods", "Methods", "cards", cards([
        ("Email Us", "Reach our team directly."),
        ("Contact Form", "Send details through a secure form."),
        ("Request a Consultation", "Book time with our specialists."),
        ("Support Inquiries", "Get help with active cases."),
    ]))
    add("contact", "audiences", "Audiences", "cards", cards([
        ("Business Leaders", "Hiring plans, team scaling, and talent strategy."),
        ("Prospective Partners", "Collaboration and ecosystem opportunities."),
        ("Media & Press", "Stories, interviews, and brand inquiries."),
        ("General Questions", "Anything else—we’re happy to help."),
    ]))
    add("contact", "journey", "Journey", "steps", cards([
        ("Reach Out", "Send your inquiry through your preferred channel."),
        ("We Review", "Our team understands your needs and context."),
        ("We Respond", "You get a clear, timely answer."),
        ("We Take Action", "We move forward with the right next step."),
    ]))
    add("contact", "helpTopics", "Help topics", "cards", cards([
        ("Explore Solutions", "Understand how we can support your goals."),
        ("Partnerships", "Discover ways to collaborate and co-create."),
        ("Platform Support", "Get help with access, features, and more."),
        ("Resources & Education", "Find tools, guides, and learning materials."),
        ("Feedback & Ideas", "Share suggestions to help us improve."),
    ]))
    add("contact", "commitments", "Commitments", "cards", cards([
        ("Fast Response", "We aim to respond to all inquiries within one business day."),
        ("Clear & Honest", "Expect transparent answers and realistic guidance."),
        ("Human Centered", "Real people, real conversations, every time."),
        ("Quality First", "We're committed to exceptional service and support."),
    ]))
    add("contact", "secureTags", "Secure tags", "cards", notes([
        "100% Secure",
        "Private & Confidential",
        "Verified Access",
    ]))
    add("contact", "talkPoints", "Talk points", "cards", notes([
        "No obligation",
        "Personalized discussion",
        "Actionable next steps",
    ]))
    add("contact", "sla", "SLA", "cards", cards([
        ("Timely Replies", "We aim to respond within 24 hours."),
        ("Case Ownership", "A clear owner follows your request through."),
        ("Ongoing Support", "Help continues after the first conversation."),
    ]))
    add("contact", "content", "Content", "cards", [
        F("secure_text", "Secure text", "Every inquiry is protected with encryption and handled confidentially by our team. Your details stay private—always.", "textarea"),
        F("talk_text", "Talk text", "Prefer a live conversation? Schedule time with a specialist.", "textarea"),
        F("reach_text", "Reach text", "Pick the channel that fits your request.", "textarea"),
        F("who_text", "Who text", "We welcome the right conversations from every side of our network.", "textarea"),
        F("journey_text", "Journey text", "From first message to meaningful action.", "textarea"),
        F("help_text", "Help text", "Pick a topic—we'll guide you to the right next step.", "textarea"),
        F("commit_text", "Commit text", "Clear standards for every conversation.", "textarea"),
        F("commit_foot", "Commit footer", "Your success matters to us, and we're with you for the long run.", "textarea"),
    ])
    add("contact", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Send a message or book a consultation—we're ready when you are.", "textarea"),
    ])

    # --- privacy-policy ---
    add("privacy-policy", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "Your privacy. Our responsibility."),
        F("terms_pill", "Terms eyebrow", "Clear rules. Fair use."),
        F("terms_title", "Terms title", "Terms of Use"),
        F("terms_subtitle", "Terms subtitle", "These Terms explain how you may use THE SYSTEM website, platform, and services—and what we expect from every user.", "textarea"),
        F("meta", "Meta", "Last updated: August 2026"),
    ])
    add("privacy-policy", "privacyHighlights", "Privacy highlights", "cards", cards([
        ("Your Privacy First", "We protect your data with care and clear standards."),
        ("Secure & Protected", "Encryption and restricted access keep information safe."),
        ("Transparent", "You always know what we collect and why we use it."),
        ("Your Control", "Request access, updates, or deletion whenever you need."),
    ]))
    add("privacy-policy", "privacySections", "Privacy sections", "cards", [
        F("item_0_title", "Item 1 — title", "Introduction"),
        F("item_0_body_0", "Item 1 body 1", "This Privacy Policy explains how THE SYSTEM LLC (“THE SYSTEM,” “we,” “us,” or “our”) collects, uses, and protects personal information when you visit our website, use our platform, or interact with our services.", "textarea"),
        F("item_0_body_1", "Item 1 body 2", "By using our services, you acknowledge this policy. If you do not agree, please do not use the platform.", "textarea"),
        F("item_1_title", "Item 2 — title", "Information We Collect"),
        F("item_1_body_0", "Item 2 body 1", "We may collect information you provide directly, such as your name, email address, phone number, company details, role preferences, and messages submitted through forms or applications.", "textarea"),
        F("item_1_body_1", "Item 2 body 2", "We may also collect technical data such as device type, browser, IP address, pages visited, and approximate location to improve performance, security, and user experience.", "textarea"),
        F("item_2_title", "Item 3 — title", "How We Use Your Information"),
        F("item_2_body_0", "Item 3 body 1", "We use your information to operate and improve our services, respond to inquiries, match talent with opportunities, deliver training and support, and communicate important updates.", "textarea"),
        F("item_2_body_1", "Item 3 body 2", "We may also use aggregated or anonymized data for analytics and service improvement. We do not sell your personal information to third parties.", "textarea"),
        F("item_3_title", "Item 4 — title", "Consent & Communications"),
        F("item_3_body_0", "Item 4 body 1", "When you contact us or create a profile, you may receive service-related messages, application updates, and responses to your requests.", "textarea"),
        F("item_3_body_1", "Item 4 body 2", "Where required, we will ask for consent before sending marketing communications. You can unsubscribe or update preferences at any time using the links in our emails or by contacting us.", "textarea"),
        F("item_4_title", "Item 5 — title", "Phone and SMS Communications"),
        F("item_4_body_0", "Item 5 body 1", "If you provide a phone number, we may use it to contact you about your inquiry, application, interview scheduling, or account support.", "textarea"),
        F("item_4_body_1", "Item 5 body 2", "Message frequency varies. Message and data rates may apply. You can opt out of SMS communications by following the instructions in the message or by contacting us directly.", "textarea"),
        F("item_5_title", "Item 6 — title", "Data Sharing & Third Parties"),
        F("item_5_body_0", "Item 6 body 1", "We may share information with trusted service providers who help us operate the platform (for example hosting, analytics, or communication tools), under appropriate confidentiality and security obligations.", "textarea"),
        F("item_5_body_1", "Item 6 body 2", "We may also share information when required by law, to protect rights and safety, or with your direction—such as sharing candidate details with an employer during a hiring process.", "textarea"),
        F("item_6_title", "Item 7 — title", "Your Rights & Choices"),
        F("item_6_body_0", "Item 7 body 1", "Depending on your location, you may have rights to access, correct, delete, or restrict processing of your personal information, and to object to certain uses.", "textarea"),
        F("item_6_body_1", "Item 7 body 2", "To exercise these rights, contact us at hello@thesystem.io. We will respond within a reasonable timeframe.", "textarea"),
        F("item_7_title", "Item 8 — title", "Policy Updates"),
        F("item_7_body_0", "Item 8 body 1", "We may update this Privacy Policy from time to time. The “Last updated” date at the top of this page will change when we do.", "textarea"),
        F("item_7_body_1", "Item 8 body 2", "Continued use of our services after an update means you accept the revised policy, unless applicable law requires additional consent.", "textarea"),
    ])
    add("privacy-policy", "termsSections", "Terms sections", "cards", cards([
        ("Acceptance of Terms", "By accessing or using THE SYSTEM website, platform, or services, you agree to these Terms of Use and our Privacy Policy. If you do not agree, do not use the services."),
        ("Use of the Platform", "You may use the platform only for lawful purposes related to exploring remote opportunities, hiring talent, learning, or partnering with THE SYSTEM. You must not misuse, disrupt, or attempt unauthorized access to the platform."),
        ("User Responsibilities", "You are responsible for the accuracy of information you submit, keeping account credentials secure, and using communications and materials in a professional, lawful manner."),
        ("Communication Consent & Contact Permissions", "By submitting your contact details, you consent to receive service-related messages by email, phone, or SMS as needed to process your request. Marketing messages are sent only where permitted."),
        ("Privacy & Data Use", "Our collection and use of personal information is described in the Privacy Policy. Using the services means you understand how we handle data for matching, support, and platform operations."),
        ("Intellectual Property", "All content, branding, designs, and materials on the platform are owned by THE SYSTEM or its licensors. You may not copy, distribute, or reuse them without prior written permission."),
        ("Contact", "For questions about these Terms of Use, contact legal@thesystem.io or hello@thesystem.io."),
    ]))
    add("privacy-policy", "content", "Content", "cards", [
        F("trust_text", "Trust text", "Your trust matters. We never sell your personal information to third parties.", "textarea"),
        F("terms_trust_text", "Terms trust text", "Using our services means you agree to these Terms of Use.", "textarea"),
        F("terms_lead", "Terms lead", "Please read these Terms carefully. They govern your access to and use of THE SYSTEM website, platform, and related services.", "textarea"),
    ])
    add("privacy-policy", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Our team is happy to clarify how we handle data and communications.", "textarea"),
    ])

    # --- home-service-operations ---
    add("home-service-operations", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "Home Service Operations Center"),
    ])
    add("home-service-operations", "valueProps", "Value props", "cards", titled([
        "US-Based Support Teams",
        "Seamless With Your Systems",
        "Scalable As You Grow",
        "Results You Can Measure",
    ]))
    add("home-service-operations", "categories", "Categories", "cards", titled([
        "HVAC",
        "Appliance Repair",
        "Plumbing",
        "Electrical",
        "Garage Door",
        "Locksmith",
        "Roofing",
        "Solar",
        "Painting",
        "Flooring",
        "Remodeling",
        "Windows & Doors",
        "Landscaping",
        "Irrigation",
        "Pool & Spa",
        "Handyman",
        "Pest Control",
        "Cleaning Services",
        "Restoration",
        "Water Damage",
        "Gutter Services",
        "Chimney Services",
        "Septic Services",
        "Junk Removal",
    ]))
    add("home-service-operations", "problems", "Problems", "cards", cards([
        ("Missed Calls", "Lost leads after hours and during peak days."),
        ("Dispatch Delays", "Slow handoffs between CSR and field teams."),
        ("Scheduling Chaos", "Overlaps, gaps, and unclear job status."),
        ("Inbox Overload", "Customer messages pile up without owners."),
        ("Route Friction", "Technicians waste time between jobs."),
        ("After-Hours Gaps", "No coverage when customers still need help."),
        ("CRM Drift", "Notes and follow-ups get inconsistent."),
        ("Hard to Scale", "Growth outpaces internal ops capacity."),
    ]))
    add("home-service-operations", "handles", "Handles", "cards", cards([
        ("Inbound Call Answering", "Professional call handling and intake."),
        ("Appointment Scheduling", "Book, confirm, and reschedule cleanly."),
        ("Dispatch Coordination", "Keep jobs moving with clear ownership."),
        ("Customer Messaging", "Respond, update, and follow through."),
        ("CRM Management", "Keep records and pipelines organized."),
        ("Quality Follow-Up", "Reviews, confirmations, and callbacks."),
        ("Evening Coverage", "Extend support beyond business hours."),
        ("Team Escalation", "Route issues to the right people fast."),
    ]))
    add("home-service-operations", "tools", "Tools", "cards", titled([
        "Housecall Pro",
        "Workiz",
        "Google Calendar",
        "OpenPhone",
        "Dialpad",
        "RingCentral",
        "Gmail",
        "Microsoft 365",
        "Dispatch Boards",
        "Route Planning",
        "Review Follow-Up",
        "Zapier",
    ]))
    add("home-service-operations", "ctaBenefits", "CTA benefits", "cards", titled([
        "Custom Support Plans",
        "Fast Onboarding & Easy Setup",
        "Scalable As You Grow",
        "US-Based Teams You Can Trust",
    ]))
    add("home-service-operations", "steps", "Steps", "steps", cards([
        ("Assess Your Workflow", "We learn how your phones, jobs, and systems run today."),
        ("Map Responsibilities", "We define clear ownership for every ops task."),
        ("Assign Your Support Team", "Dedicated remote talent matched to your model."),
        ("Onboard Into Systems", "We plug into your tools and process standards."),
        ("Run Daily Operations", "Your team stays focused while we keep ops moving."),
    ]))
    add("home-service-operations", "models", "Models", "cards", cards([
        ("Dedicated Dispatcher", "One focused operator owning scheduling and coordination."),
        ("Dispatcher + CSR", "Split coverage for calls, booking, and dispatch flow."),
        ("Evening Coverage", "Extend support into after-hours demand windows."),
        ("Full Remote Office Team", "A complete remote ops layer for growing companies."),
    ]))
    add("home-service-operations", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Tell us how your home service business runs today. We'll map the right remote ops support so phones get answered, jobs stay scheduled, and your team can focus on the work in the field.", "textarea"),
        F("form_title", "Form title", "Ready for a custom support plan?"),
        F("form_text", "Form text", "Share your business details, tools, and coverage needs. We'll recommend the right remote ops setup for your home service operation.", "textarea"),
        F("form_note", "Form note", "We typically respond within 1 business day."),
    ])

    # --- logistics-dispatch ---
    add("logistics-dispatch", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "Dispatch Support for Owner-Operators, Carriers & Fleets"),
    ])
    add("logistics-dispatch", "heroBenefits", "Hero benefits", "cards", cards([
        ("No Upfront Fees", "Pay only when we book a load."),
        ("Carrier-First", "We work for you, not the brokers."),
        ("More Miles, Less Stress", "We handle the calls. You keep rolling."),
        ("Real People, Real Results", "U.S.-based dispatch experts you can count on."),
    ]))
    add("logistics-dispatch", "equipmentTypes", "Equipment types", "cards", titled([
        "Dry Van",
        "Reefer",
        "Flatbed",
        "Step Deck",
        "Power Only",
        "Hot Shot",
        "Box Truck",
        "Sprinter & Cargo Van",
    ]))
    add("logistics-dispatch", "audience", "Audience", "cards", cards([
        ("New Owner-Operators", "Get professional dispatch support from day one and build a profitable business faster."),
        ("Small Fleets", "Keep your trucks consistent, reduce empty miles, and maximize your profits."),
        ("Growing Carriers", "Scale with confidence. We help you cover more lanes and increase your margins."),
        ("Established Trucking Companies", "Offload dispatch, improve efficiency, and let us handle the day-to-day so you can focus on growth."),
    ]))
    add("logistics-dispatch", "handleItems", "Handle items", "cards", cards([
        ("Load Search & Booking", "We find high-quality loads that fit your trucks and lanes."),
        ("Broker Communication", "We communicate professionally and handle all follow-ups."),
        ("Rate Negotiation", "We negotiate the best possible rates on your behalf."),
        ("Route Planning", "Smart routing to reduce empty miles and increase profit."),
        ("Check Calls & Updates", "Real-time updates so you always know what's next."),
        ("POD / BOL / Invoicing", "We handle documents and ensure fast, accurate turnaround."),
        ("Detention / TONU Follow-Up", "We fight for every dollar you're owed."),
        ("After-Hours Support", "24/7 dispatchers ready when you need us most."),
    ]))
    add("logistics-dispatch", "highlights", "Highlights", "cards", cards([
        ("Proactive Load Planning", "We plan ahead to keep your trucks moving and profitable."),
        ("Real-Time Tracking", "Live updates and alerts keep you and your drivers aligned."),
        ("Driver-Centric Support", "We communicate with drivers clearly and professionally."),
        ("Accurate & Compliant", "Paperwork done right, on time, every time."),
        ("After-Hours Coverage", "24/7 support so your operations never stop."),
    ]))
    add("logistics-dispatch", "lifecycle", "Lifecycle", "cards", titled([
        "Load Booking",
        "Route Planning",
        "Dispatch & Tracking",
        "In Transit Updates",
        "POD & Documents",
        "Settlement & Reporting",
    ]))
    add("logistics-dispatch", "metrics", "Metrics", "cards", titled([
        "Active Loads",
        "Drivers On Duty",
        "Trailers In Use",
        "Avg. Rate / Mile",
        "Fuel Avg. / Gal",
        "Documents Today",
    ]))
    add("logistics-dispatch", "support", "Support", "cards", cards([
        ("Load Booking & Rate Negotiation", "Book freight that fits your trucks, lanes, and rate goals."),
        ("Broker Communication", "Professional communication that builds and maintains strong broker relationships."),
        ("Track & Trace", "Monitor loads and escalate issues before they snowball."),
        ("Driver Support", "Keep drivers informed with clear check-calls and next steps."),
        ("Documentation & Uploads", "Collect PODs, rate cons, and support settlement readiness."),
        ("After-Hours Coverage", "Extend dispatch support beyond standard business hours."),
    ]))
    add("logistics-dispatch", "snapshot", "Snapshot", "cards", titled([
        "Years of Experience",
        "Trucks Supported",
        "Load Booking Success Rate",
        "Deadhead Reduction",
        "Dispatch Coverage",
        "On-Time Delivery",
    ]))
    add("logistics-dispatch", "perfStats", "Performance stats", "cards", titled([
        "Loads Booked This Month",
        "Average RPM All Equipment",
        "Deadhead Reduction",
        "On-Time Delivery",
        "Active Trucks Supported",
        "Driver Retention Average",
    ]))
    add("logistics-dispatch", "testimonials", "Testimonials", "cards", [
        F("item_0_quote", "Item 1 — quote", "THE SYSTEM keeps my truck loaded every week. Rates are stronger and I finally have time to run the business.", "textarea"),
        F("item_0_name", "Item 1 — name", "Mike R."),
        F("item_0_role", "Item 1 — role", "Owner-Operator, Dry Van"),
        F("item_1_quote", "Item 2 — quote", "We cut empty miles and stopped chasing brokers. Their dispatch team feels like part of our company.", "textarea"),
        F("item_1_name", "Item 2 — name", "Sarah K."),
        F("item_1_role", "Item 2 — role", "Fleet Manager, 12 Trucks"),
        F("item_2_quote", "Item 3 — quote", "Paperwork, check calls, and after-hours issues are handled. Drivers stay moving and customers stay happy.", "textarea"),
        F("item_2_name", "Item 3 — name", "James T."),
        F("item_2_role", "Item 3 — role", "Carrier Owner, Reefer"),
    ])
    add("logistics-dispatch", "faqs", "FAQs", "faq", cards([
        ("How does your dispatch service work?", "We assign dedicated remote dispatchers who book loads, communicate with brokers, track freight, and support drivers through your preferred tools and workflows."),
        ("Do I need to sign a long-term contract?", "No. We offer flexible support models so you can start with the coverage you need and scale up or adjust as your fleet and lanes grow."),
        ("What equipment and software do you dispatch with?", "We adapt to the systems you already use — load boards, ELDs, TMS platforms, messaging apps, and document workflows — so your team does not have to change tools."),
        ("How do I get started?", "Share your fleet size, lanes, and coverage needs. We map the right dispatch support model, onboard your workflows, and get your team moving quickly."),
    ]))
    add("logistics-dispatch", "content", "Content", "cards", [
        F("equip_title", "Equip title", "Trusted by Carriers of All Types"),
        F("audience_title", "Audience title", "Who This Service Is For"),
        F("handle_title", "Handle title", "What We Handle For You"),
        F("support_text", "Support text", "Specialized coverage across booking, tracking, drivers, and documents.", "textarea"),
        F("perf_title", "Perf title", "The System Performance Snapshot"),
        F("quotes_title", "Quotes title", "Trusted by Carriers Nationwide"),
    ])
    add("logistics-dispatch", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Tell us about your needs and we'll create the perfect solution for your business.", "textarea"),
    ])

    # --- partner-network ---
    add("partner-network", "hero", "Hero", "hero", [
        F("pill", "Eyebrow", "Partner Network"),
    ])
    add("partner-network", "heroPoints", "Hero points", "cards", titled([
        "Real remote opportunities from global companies",
        "Stronger careers, better futures",
        "End-to-end support you can trust",
    ]))
    add("partner-network", "flow", "Flow", "cards", titled([
        "Education Partners",
        "Screening & Evaluation",
        "Training & Preparation",
        "Matching to Opportunities",
        "Placement in Remote Roles",
    ]))
    add("partner-network", "partnerStats", "Partner stats", "cards", titled([
        "Global Reach",
        "Active Partners",
        "Lives Impacted",
        "Remote Roles Filled",
        "Partner Since",
    ]))
    add("partner-network", "partnerTypes", "Partner types", "cards", cards([
        ("Universities", "Empower students with global career pathways."),
        ("Training Centers", "Equip learners with in-demand remote work skills."),
        ("English Schools", "Improve communication skills for global opportunities."),
        ("IT Academies", "Develop technical talent ready for remote roles."),
        ("Logistics Academies", "Prepare specialists for operations, dispatch & supply chain."),
        ("Professional Communities", "Help members grow and access new opportunities."),
        ("Independent Instructors", "Support learners with job-ready skills and guidance."),
    ]))
    add("partner-network", "steps", "Steps", "steps", cards([
        ("Refer or Submit Candidates", "Share motivated and qualified learners with us."),
        ("Screening & Evaluation", "We assess skills, experience and communication readiness."),
        ("Training & Preparation", "We provide resources, sessions and guidance to build job-ready skills."),
        ("Matching to Opportunities", "We match the right candidates with suitable remote roles."),
        ("Placement & Onboarding", "Candidates get placed and start their remote careers."),
    ]))
    add("partner-network", "gains", "Gains", "cards", cards([
        ("Global Career Impact", "Help learners access meaningful remote work worldwide."),
        ("Access to Opportunities", "Connect preparation to real hiring pathways."),
        ("Partner Recognition", "Build visibility as a trusted talent partner."),
        ("Capacity Building", "Strengthen your institution's outcomes and readiness."),
        ("Insights & Feedback", "Get clear progress signals across your referred talent."),
        ("Dedicated Support", "Work with a team that stays with you end to end."),
    ]))
    add("partner-network", "handles", "Handles", "cards", cards([
        ("Screening & Evaluation", "Skills, communication and readiness checks."),
        ("Training & Enablement", "Sessions, tools and job-ready preparation."),
        ("Opportunity Matching", "Role fit aligned to strengths and goals."),
        ("Placement & Onboarding", "Smooth handoff into remote careers."),
        ("Ongoing Support", "Continued coordination after placement."),
    ]))
    add("partner-network", "roles", "Roles", "cards", titled([
        "Customer Support",
        "Virtual Assistant",
        "Data Entry Specialist",
        "Sales Support",
        "Admin & CRM Coordinator",
        "Finance Support",
        "IT Support Specialist",
        "Logistics Coordinator",
    ]))
    add("partner-network", "qualities", "Qualities", "cards", cards([
        ("Clear Communication", "Candidates write and speak clearly across remote teams."),
        ("Tech Adaptability", "Comfortable learning tools and workflows quickly."),
        ("Reliability", "Consistent delivery, ownership, and follow-through."),
        ("Problem Solving", "Thinks critically and resolves issues independently."),
        ("Professional Attitude", "Polished, client-ready presence in every interaction."),
        ("Continuous Learner", "Improves skills and stays ready for new challenges."),
    ]))
    add("partner-network", "ctaPoints", "CTA points", "cards", titled([
        "Real remote roles from global companies",
        "End-to-end partner support",
        "Stronger careers, better futures",
    ]))
    add("partner-network", "content", "Content", "cards", [
        F("how_text", "How text", "A simple, transparent process to help your candidates reach life-changing opportunities.", "textarea"),
        F("gain_text", "Gain text", "Create meaningful impact while strengthening your institution's outcomes.", "textarea"),
        F("handles_text", "Handles text", "We manage the complex end-to-end process so you can focus on your learners.", "textarea"),
        F("portal_text", "Portal text", "Track referrals, sessions, and outcomes in one clean partner workspace.", "textarea"),
        F("roles_text", "Roles text", "Practical pathways aligned to real remote hiring demand.", "textarea"),
        F("strong_text", "Strong text", "Traits that help learners succeed in global remote roles.", "textarea"),
    ])
    add("partner-network", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Tell us about your organization and we'll explore the right partnership model.", "textarea"),
    ])

    # --- success-stories ---
    add("success-stories", "hero", "Hero", "hero", [
        F("eyebrow", "Eyebrow", "Success Stories"),
        F("highlight", "Highlight", "Real progress. Real people. Real business impact."),
    ])
    add("success-stories", "content", "Content", "cards", [
        F("featured_badge", "Featured badge", "Featured Story"),
        F("built_text", "Built text", "Real journeys follow a real process.", "textarea"),
        *cards([
            ("Apply", "Professionals apply for training and opportunities."),
            ("Train", "Learn in-demand skills through our academy."),
            ("Match", "Get matched with top remote opportunities."),
            ("Grow", "Build a career and create lasting impact."),
        ]),
    ])
    add("success-stories", "stats", "Stats", "stats", [
        F("item_0_label", "Item 1 — label", "Professionals Placed"),
        F("item_0_detail", "Item 1 — detail", "Into remote roles worldwide"),
        F("item_1_label", "Item 2 — label", "Businesses Supported"),
        F("item_1_detail", "Item 2 — detail", "Across 70+ industries"),
        F("item_2_label", "Item 3 — label", "Average Time to Placement"),
        F("item_2_detail", "Item 3 — detail", "From application to hire"),
        F("item_3_label", "Item 4 — label", "Career Progress Stories"),
        F("item_3_detail", "Item 4 — detail", "Promotions, growth & more"),
    ])
    add("success-stories", "testimonials", "Testimonials", "cards", [
        F("item_0_quote", "Item 1 — quote", "The practical training helped me land a remote Executive Assistant role faster than I expected.", "textarea"),
        F("item_0_name", "Item 1 — name", "Priya S."),
        F("item_0_role", "Item 1 — role", "Executive Assistant"),
        F("item_1_quote", "Item 2 — quote", "I went from unsure next steps to a stable remote career with clear support at every stage.", "textarea"),
        F("item_1_name", "Item 2 — name", "James L."),
        F("item_1_role", "Item 2 — role", "Customer Support Specialist"),
        F("item_2_quote", "Item 3 — quote", "THE SYSTEM prepared me for remote work and matched me with a role that feels rewarding every day.", "textarea"),
        F("item_2_name", "Item 3 — name", "Daniel K."),
        F("item_2_role", "Item 3 — role", "Remote Bookkeeper"),
        F("item_3_quote", "Item 4 — quote", "Clear process, clear communication, and candidates who were ready to contribute from week one.", "textarea"),
        F("item_3_name", "Item 4 — name", "Elena V."),
        F("item_3_role", "Item 4 — role", "People Ops Manager"),
    ])
    add("success-stories", "stories", "Stories", "cards", [
        F("item_0_title", "Item 1 — title", "From Aspiring Assistant to Executive Assistant"),
        F("item_0_summary", "Item 1 — summary", "Neha joined THE SYSTEM with no prior remote experience. After training, she secured a remote Executive Assistant role.", "textarea"),
        F("item_0_body", "Item 1 — body", "Neha joined THE SYSTEM looking for a clearer remote career path. After focused training in executive support workflows, calendar ownership, and professional communication, she was matched with a growing company that needed reliable remote coordination. Within weeks she was supporting leadership, managing schedules across time zones, and contributing with confidence.", "textarea"),
        F("item_0_name", "Item 1 — name", "Neha P."),
        F("item_0_role", "Item 1 — role", "Executive Assistant"),
        F("item_0_quote", "Item 1 — quote", "THE SYSTEM matched me with the perfect role and prepared me for remote success.", "textarea"),
        F("item_1_title", "Item 2 — title", "Virtual Bookkeeper Hired in 5 Weeks"),
        F("item_1_summary", "Item 2 — summary", "A focused skills path led to a remote bookkeeping placement with strong weekly routines.", "textarea"),
        F("item_1_body", "Item 2 — body", "Aisha completed practical finance workflows and remote collaboration training, then moved into a virtual bookkeeping role supporting a distributed team.", "textarea"),
        F("item_1_name", "Item 2 — name", "Aisha M."),
        F("item_1_role", "Item 2 — role", "Virtual Bookkeeper"),
        F("item_1_quote", "Item 2 — quote", "I finally had a clear path from learning to paid remote work.", "textarea"),
        F("item_2_title", "Item 3 — title", "Operations Hire That Scaled Support Capacity"),
        F("item_2_summary", "Item 3 — summary", "A SaaS team filled a remote ops seat quickly with a ready-to-contribute professional.", "textarea"),
        F("item_2_body", "Item 3 — body", "The hiring team needed dependable remote operations support. THE SYSTEM aligned role requirements, shortlisted ready candidates, and helped complete onboarding with clarity.", "textarea"),
        F("item_2_name", "Item 3 — name", "Samir T."),
        F("item_2_role", "Item 3 — role", "Operations Associate"),
        F("item_2_quote", "Item 3 — quote", "The match was accurate and the first month felt productive immediately.", "textarea"),
        F("item_3_title", "Item 4 — title", "From Training Graduate to Team Lead Track"),
        F("item_3_summary", "Item 4 — summary", "Career Lab coaching helped Laylo grow beyond her first remote placement.", "textarea"),
        F("item_3_body", "Item 4 — body", "After placement, Laylo continued with Career Lab coaching, improved stakeholder communication, and moved toward leadership responsibilities.", "textarea"),
        F("item_3_name", "Item 4 — name", "Laylo S."),
        F("item_3_role", "Item 4 — role", "Support Specialist"),
        F("item_3_quote", "Item 4 — quote", "Growth did not stop at hiring — support continued as my role expanded.", "textarea"),
        F("item_4_title", "Item 5 — title", "Customer Success Coverage Across Time Zones"),
        F("item_4_summary", "Item 5 — summary", "A business expanded coverage without sacrificing response quality.", "textarea"),
        F("item_4_body", "Item 5 — body", "With THE SYSTEM talent, the company added reliable CS coverage and improved first-response consistency for global customers.", "textarea"),
        F("item_4_name", "Item 5 — name", "Daniel W."),
        F("item_4_role", "Item 5 — role", "Customer Success Manager"),
        F("item_4_quote", "Item 5 — quote", "We gained coverage and quality at the same time.", "textarea"),
        F("item_5_title", "Item 6 — title", "Remote Sales Support Role in 4 Weeks"),
        F("item_5_summary", "Item 6 — summary", "Malika used communication training to step into a sales support seat.", "textarea"),
        F("item_5_body", "Item 6 — body", "Through Academy practice and interview prep, Malika presented confidently and secured a remote sales support role aligned with her strengths.", "textarea"),
        F("item_5_name", "Item 6 — name", "Malika N."),
        F("item_5_role", "Item 6 — role", "Sales Support Associate"),
        F("item_5_quote", "Item 6 — quote", "Interview prep made me feel ready instead of guessing.", "textarea"),
        F("item_6_title", "Item 7 — title", "Executive Support Matched in One Screening Cycle"),
        F("item_6_summary", "Item 7 — summary", "A founder found reliable calendar and communication support remotely.", "textarea"),
        F("item_6_body", "Item 7 — body", "After one screening cycle, the founder hired a remote executive support professional prepared for async collaboration and priority management.", "textarea"),
        F("item_6_name", "Item 7 — name", "James C."),
        F("item_6_role", "Item 7 — role", "Founder, Growth Studio"),
        F("item_6_quote", "Item 7 — quote", "It felt like hiring someone already familiar with remote standards.", "textarea"),
        F("item_7_title", "Item 8 — title", "From First Remote Job to Stronger Portfolio"),
        F("item_7_summary", "Item 8 — summary", "Zarina built proof of work and moved into higher-responsibility tasks.", "textarea"),
        F("item_7_body", "Item 8 — body", "Ongoing mentoring helped Zarina document outcomes, improve delivery habits, and earn broader ownership in her remote role.", "textarea"),
        F("item_7_name", "Item 8 — name", "Zarina A."),
        F("item_7_role", "Item 8 — role", "Admin Coordinator"),
        F("item_7_quote", "Item 8 — quote", "I learned how to show impact, not just complete tasks.", "textarea"),
        F("item_8_title", "Item 9 — title", "Faster Onboarding Reduced Manager Overhead"),
        F("item_8_summary", "Item 9 — summary", "Structured preparation shortened the first 30 days for a new hire.", "textarea"),
        F("item_8_body", "Item 9 — body", "Because candidates arrived with remote readiness training, managers spent less time on basics and more on role-specific coaching.", "textarea"),
        F("item_8_name", "Item 9 — name", "Omar H."),
        F("item_8_role", "Item 9 — role", "Team Manager"),
        F("item_8_quote", "Item 9 — quote", "Onboarding felt lighter and outcomes showed up earlier.", "textarea"),
        F("item_9_title", "Item 10 — title", "CRM Coordinator Placed After Career Lab"),
        F("item_9_summary", "Item 10 — summary", "Hands-on CRM practice translated directly into a placement-ready profile.", "textarea"),
        F("item_9_body", "Item 10 — body", "Nodira practiced CRM workflows in Academy and Career Lab, then matched into a coordinator role supporting pipeline hygiene and follow-ups.", "textarea"),
        F("item_9_name", "Item 10 — name", "Nodira B."),
        F("item_9_role", "Item 10 — role", "CRM Coordinator"),
        F("item_9_quote", "Item 10 — quote", "Practice made the interview feel familiar.", "textarea"),
        F("item_10_title", "Item 11 — title", "Reliable Remote Admin Support in Peak Season"),
        F("item_10_summary", "Item 11 — summary", "A seasonal workload was handled without lowering quality standards.", "textarea"),
        F("item_10_body", "Item 11 — body", "THE SYSTEM helped fill a temporary surge with a remote-ready admin professional who maintained quality under volume.", "textarea"),
        F("item_10_name", "Item 11 — name", "Kevin P."),
        F("item_10_role", "Item 11 — role", "Ops Director"),
        F("item_10_quote", "Item 11 — quote", "We got capacity without chaos.", "textarea"),
        F("item_11_title", "Item 12 — title", "Communication Skills Unlocked Better Opportunities"),
        F("item_11_summary", "Item 12 — summary", "Stronger writing and speaking opened higher-fit remote roles.", "textarea"),
        F("item_11_body", "Item 12 — body", "Sevara improved business communication through Academy modules and moved from general applications into stronger, better-aligned interviews.", "textarea"),
        F("item_11_name", "Item 12 — name", "Sevara D."),
        F("item_11_role", "Item 12 — role", "Client Communications Associate"),
        F("item_11_quote", "Item 12 — quote", "Clear communication changed my opportunities.", "textarea"),
    ])
    add("success-stories", "cta", "CTA", "cta", [
        F("subtitle", "Subtitle", "Join thousands of professionals and businesses achieving more with THE SYSTEM.", "textarea"),
    ])
