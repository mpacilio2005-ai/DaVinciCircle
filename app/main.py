# app/main.py
from orchestrator import run_brief
import json

def main():
    brief = "Sono FIAT e voglio una campagna di Natale memorabile che unisca tecnologia e famiglia."
    print("Brief cliente:")
    print(brief)
    print("\nEseguo il circolo dei geni con scoring avanzato...\n")
    results = run_brief(brief, rounds=3, top_k=3)
    print("Idee finali selezionate:\n")
    print(json.dumps(results, indent=2, ensure_ascii=False))
    print("\nRisultati completi salvati in output.json e log in davincircle.log")

if __name__ == "__main__":
    main()
