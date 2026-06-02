"""AI-powered email generation + sending via SendGrid."""

import os
from typing import Optional
from backend.core.config import GEMINI_API_KEY, SENDGRID_API_KEY, FROM_EMAIL


# ---------- AI Email Generation ----------

def generate_email(
    business_name: str,
    industry: Optional[str],
    owner_name: Optional[str],
    location: Optional[str],
    rating: Optional[float],
    tone: str = "professional",
) -> dict:
    """Generate a personalized sales email using Gemini."""
    if not GEMINI_API_KEY:
        return _fallback_email(business_name, owner_name, tone)

    try:
        import google.genai as genai
    except ImportError:
        return _fallback_email(business_name, owner_name, tone)

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        greeting = "Hi" if owner_name else "Hello"
        name_part = f" {owner_name}" if owner_name else " Team"

        industry_desc = f"in the {industry} industry" if industry else ""
        location_desc = f" in {location}" if location else ""

        tone_guide = {
            "professional": "Keep it professional, concise, and value-focused. Use a formal but warm tone.",
            "friendly": "Use a friendly, conversational tone. Be approachable and genuine.",
            "urgent": "Create a slight sense of urgency. Emphasize that competitors are already switching.",
        }
        tone_prompt = tone_guide.get(tone, tone_guide["professional"])

        prompt = f"""You are a credit card processing sales representative writing a personalized cold email.

Business: {business_name}
Industry: {industry or "general retail"}
Location: {location or "unknown"}
Owner: {owner_name or "unknown"}
Rating: {rating or "unknown"}/5

{Tone_prompt}

Write a short email (3-4 paragraphs max) that:
1. Opens with a genuine compliment or observation about their business
2. Briefly introduces yourself and that you help businesses save on credit card processing fees
3. Mentions that you've worked with similar {industry or "local"} businesses to reduce their processing costs
4. Offers a free rate comparison or audit — no obligation
5. Has a clear call to action (reply or schedule a quick call)

Sign it as "Kurt" with no company name.

DO NOT use placeholders like [Business Name]. Use the actual business name.
DO NOT make claims you can't back up.
Keep it to 150-200 words total.
Write the subject line on the first line prefixed with "Subject: "."""

        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
        )
        text = response.text.strip()

        # Parse subject from first line
        lines = text.split("\n", 1)
        subject = ""
        body = text
        if lines[0].lower().startswith("subject:"):
            subject = lines[0].replace("Subject:", "", 1).strip()
            body = lines[1].strip() if len(lines) > 1 else ""

        # Fallback subject if parsing failed
        if not subject:
            subject = f"Helping {business_name} save on credit card processing"

        # Clean the body (remove quoted original/instructions)
        body = _clean_body(body)

        return {"subject": subject, "body": body}

    except Exception as e:
        print(f"Gemini email generation failed: {e}")
        return _fallback_email(business_name, owner_name, tone)


def _clean_body(body: str) -> str:
    """Remove any meta-instructions from the generated body."""
    lines = body.split("\n")
    cleaned = []
    for line in lines:
        if line.strip().lower().startswith(("here is", "sure!", "okay,", "i hope")):
            continue
        cleaned.append(line)
    return "\n".join(cleaned).strip()


def _fallback_email(business_name: str, owner_name: Optional[str], tone: str) -> dict:
    """Template fallback when AI is unavailable."""
    greeting = "Hi" if owner_name else "Hello"
    name_part = f" {owner_name}" if owner_name else " Team"
    subject = f"Helping {business_name} reduce credit card processing fees"

    body = f"""{greeting}{name_part},

I've been following {business_name} and noticed what a great reputation you've built.

I specialize in helping local businesses like yours reduce their credit card processing fees — often saving 20-40% compared to what they're currently paying.

I'd love to offer you a free, no-obligation rate comparison. Many of the businesses I've worked with were surprised to see how much they were overpaying.

Would you be open to a quick 5-minute call this week to see if it makes sense for {business_name}?

Best,
Kurt"""

    return {"subject": subject, "body": body}


# ---------- Email Sending (SendGrid) ----------

async def send_email(
    to_email: str,
    subject: str,
    body: str,
    from_email: Optional[str] = None,
) -> dict:
    """Send an email via SendGrid API."""
    if not SENDGRID_API_KEY:
        print("SENDGRID_API_KEY not configured; logging instead of sending.")
        print(f"TO: {to_email}")
        print(f"SUBJECT: {subject}")
        print(f"BODY: {body[:200]}...")
        return {
            "status": "logged",
            "message": "SendGrid not configured — email logged to console",
        }

    try:
        from sendgrid import SendGridAPIClient
        from sendgrid.helpers.mail import Mail, Email, To, Content

        message = Mail(
            from_email=from_email or FROM_EMAIL,
            to_emails=to_email,
            subject=subject,
            plain_text_content=body,
        )

        sg = SendGridAPIClient(SENDGRID_API_KEY)
        response = sg.send(message)

        return {
            "status": "sent" if response.status_code in (200, 201, 202) else "error",
            "status_code": response.status_code,
            "message": f"SendGrid response: {response.status_code}",
        }

    except Exception as e:
        print(f"SendGrid send failed: {e}")
        return {"status": "error", "message": str(e)}
