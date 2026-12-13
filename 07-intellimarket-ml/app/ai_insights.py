import os


def key():
    try:
        import streamlit as st
        secret = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        # Local runs may have no secrets file.
        secret = None
    return secret or os.getenv("GEMINI_API_KEY")


def respond(instructions, fallback):
    try:
        token = key()
        if token:
            from google import genai
            with genai.Client(api_key=token, http_options={"timeout": 10000}) as client:
                answer = client.models.generate_content(
                    model=os.getenv(
                        "GEMINI_MODEL",
                        "gemini-3.1-flash-lite"),
                    contents=instructions +
                    " Use only these facts. Avoid causal claims. Keep under 150 words. " +
                    fallback)
                if answer.text and answer.text.strip():
                    return answer.text, "Gemini"
    except Exception:
        # Provider errors can contain sensitive request details.
        pass
    return fallback, "Offline mode"


def explain_prediction(probability, changes):
    facts = [f"Estimated chance of no order in 120 days is {probability:.1%}."]
    for label, (value, reference, change) in changes.items():
        facts.append(
            f"Changing {label} from {value:.0f} to {reference:.0f} alone changes the estimate by {change:+.1%} points." .replace(
                "% points",
                " percentage points"))
    return respond("Explain this customer risk in everyday language.", " ".join(facts))


def segment_strategy(profiles):
    plan = "\n\n".join(
        f"**{p['name']}** ({p['customers']:,} customers, {p['frequency']} orders on average, {p['return_rate']:.0%} returned). {p['action']}" for p in profiles)
    return respond("Give a campaign and success measure per group.", plan)


def model_report_summary(metrics):
    price, churn, groups = [metrics[k] for k in ("price", "churn", "segments")]
    reg = price["comparison"][price["winner"]]
    clf = churn["comparison"][churn["winner"]]
    return respond("Brief a retail director on risks and next steps.",
                   f"Average absolute MRP error is INR {reg['MAE']:,.0f}. Review large quotes manually. At {clf['threshold']:.0%} risk the outreach list captures {clf['recall']:.1%} of churners with {clf['precision']:.1%} precision. Test low-cost reminders against a control group. The {groups['k']} segments overlap (silhouette {max(groups['scores']):.2f}).")
