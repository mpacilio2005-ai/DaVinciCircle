# app/orchestrator.py
from agent import Agent
from retriever import Retriever
from moderator import summarize_and_score, pick_top
import logging
import json
from datetime import datetime

# setup simple logging to file
logging.basicConfig(filename="davincircle.log", level=logging.INFO, format="%(asctime)s %(message)s")

def build_agents(active_names=None):
    all_agents = [
        Agent("Leonardo", "Visione visuale e prototipazione"),
        Agent("Tesla", "Scommessa tecnologica e wow factor"),
        Agent("Edison", "Pragmatismo industriale e scalabilità"),
        Agent("Jobs", "Storytelling e packaging"),
        Agent("Lovelace", "Personalizzazione digitale"),
        Agent("Turing", "Meccanica logica e ottimizzazione")
    ]
    if not active_names:
        return all_agents
    return [a for a in all_agents if a.name in active_names]

def run_brief(brief_text, rounds=3, top_k=3, active_agent_names=None):
    retriever = Retriever()
    sample_docs = [
        "FIAT storia del brand e valori: famiglia, mobilità urbana, design italiano.",
        "Esempi di campagne natalizie automobilistiche: spot emozionali, eventi locali.",
        "Tecnologie AR e IoT per esperienze in concessionaria.",
        "Best practice social challenge e hashtag virali per brand automotive.",
        "Case study: limited edition e co-branding per festività."
    ]
    retriever.add_documents(sample_docs)

    agents = build_agents(active_agent_names)
    context = ""
    all_contributions = []
    for r in range(rounds):
        round_contribs = []
        for a in agents:
            ctx = retriever.get_context_for_agent(a.name, brief_text)
            contrib = a.propose(brief_text, context=ctx)
            round_contribs.append(contrib)
            logging.info(f"Round {r+1} Agent {a.name} contrib: {contrib['idea']}")
        all_contributions.extend(round_contribs)
        context = " | ".join([c["idea"] for c in all_contributions[-12:]])

    brand_keywords = ["fiat", "famiglia", "design", "italia", "mobilità", "concessionaria", "natale"]
    brand_texts = [
        "FIAT è un brand italiano che parla di famiglia, design e mobilità urbana sostenibile.",
        "Valori FIAT: accessibilità, design italiano, connessione con la comunità."
    ]
    scored = summarize_and_score(all_contributions, retriever, brand_keywords, brand_texts)
    top = pick_top(scored, k=top_k)

    # salva log dettagliato e output
    timestamp = datetime.utcnow().isoformat()
    out = {
        "timestamp": timestamp,
        "brief": brief_text,
        "rounds": rounds,
        "agents": [a.name for a in agents],
        "all_contributions": all_contributions,
        "top": top
    }
    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    logging.info(f"Completed run. Top ideas: {[t['idea'] for t in top]}")
    return top
