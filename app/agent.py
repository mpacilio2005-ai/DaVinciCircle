# app/agent.py
import random

class Agent:
    def __init__(self, name, role_hint):
        self.name = name
        self.role_hint = role_hint

    def propose(self, brief, context=None):
        # Lista ampliata di idee per ridurre duplicati
        seed_ideas = [
            "evento esperienziale in concessionaria con test drive notturni a tema",
            "spot emozionale con famiglie e auto come simbolo di ritorno a casa",
            "campagna social con challenge e hashtag natalizio",
            "prodotto limited edition con packaging collezionabile",
            "installazione luminosa interattiva nelle piazze con auto al centro",
            "app AR che trasforma la città in una caccia al tesoro FIAT",
            "collaborazione con influencer per micro-eventi locali",
            "concerto itinerante sponsorizzato FIAT con auto come palco",
            "programma di gifting per clienti fedeli con esperienze VIP",
            "storytelling documentario su famiglie e viaggi natalizi",
            "pop-up store natalizio con personalizzazione live dell'auto",
            "partnership con brand di design per co-branding natalizio",
            "esperienza drive-in con proiezioni a tema FIAT",
            "campagna CSR natalizia legata alla mobilità sostenibile",
            "contest per idee creative dei clienti con premio viaggio",
            "installazione interattiva in gallerie commerciali",
            "tour virtuale 360 delle nuove FIAT con guida narrativa",
            "edizione speciale di accessori a tema Natale",
            "campagna di micro-donazioni legata a test drive",
            "serie di mini-documentari su artigiani italiani e design FIAT"
        ]
        idea = random.choice(seed_ideas)
        return {
            "agent": self.name,
            "idea": f"{self.role_hint}: {idea} per '{brief[:80]}...'",
            "detail": f"Dettaglio proposto da {self.name} su '{idea}'."
        }
