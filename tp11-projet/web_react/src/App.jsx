import { useState } from "react";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";
const API_KEY = import.meta.env.VITE_API_KEY || "";

export default function App() {
  const [form, setForm] = useState({
    montant: "1800",
    anciennete: "30",
    freq_24h: "4",
    nuit: true,
  });

  const [resultat, setResultat] = useState(null);
  const [erreur, setErreur] = useState("");
  const [chargement, setChargement] = useState(false);

  function modifier(champ, valeur) {
    setForm((precedent) => ({ ...precedent, [champ]: valeur }));
  }

  async function verifier(e) {
    e.preventDefault();
    setChargement(true);
    setErreur("");
    setResultat(null);

    if (!API_KEY) {
      setErreur("Cle API de demonstration non configuree.");
      setChargement(false);
      return;
    }

    const champs = ["montant", "anciennete", "freq_24h"];
    if (champs.some((nom) => form[nom].trim() === "")) {
      setErreur("Veuillez remplir tous les champs.");
      setChargement(false);
      return;
    }

    const donnees = {
      montant: Number(form.montant),
      anciennete: Number(form.anciennete),
      freq_24h: Number(form.freq_24h),
      nuit: form.nuit ? 1 : 0,
    };

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), 8000);

    try {
      const reponse = await fetch(`${API_URL}/v1/predict`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-API-Key": API_KEY,
        },
        body: JSON.stringify(donnees),
        signal: controller.signal,
      });

      if (!reponse.ok) {
        if (reponse.status === 401) {
          throw new Error("Application non autorisee : cle API invalide.");
        }
        if (reponse.status === 422) {
          throw new Error("Donnees saisies invalides.");
        }
        if (reponse.status === 429) {
          throw new Error("Trop de requetes. Reessayez plus tard.");
        }
        throw new Error(`Erreur du serveur (${reponse.status}).`);
      }

      const resultatAPI = await reponse.json();
      setResultat(resultatAPI);
    } catch (err) {
      if (err.name === "AbortError") {
        setErreur("Le service ne repond pas, reessayez.");
      } else if (err instanceof TypeError) {
        setErreur("Impossible de joindre l'API. Verifiez le serveur et CORS.");
      } else {
        setErreur(err.message);
      }
    } finally {
      clearTimeout(timer);
      setChargement(false);
    }
  }

  return (
    <div className="page">
      <header className="topbar">
        <div className="brand">Fraud<span>AI</span></div>
        <div className="topright">TP11 · React.js + FastAPI</div>
      </header>

      <main className="container">
        <div className="intro">
          <span className="eyebrow">INTELLIGENCE ARTIFICIELLE · MACHINE LEARNING</span>
          <h1>Detection intelligente de fraude</h1>
          <p>
            Analysez une transaction bancaire et obtenez une estimation
            du risque de fraude grace a notre modele de Machine Learning.
          </p>
        </div>

        <div className="layout">
          <section className="card">
            <div className="cardhead">
              <div>
                <span className="step">01 / ANALYSE</span>
                <h2>Informations de la transaction</h2>
              </div>
            </div>

            <form onSubmit={verifier}>
              <div className="fields">
                <label>
                  Montant de la transaction (MAD)
                  <input
                    type="number"
                    step="any"
                    value={form.montant}
                    onChange={(e) => modifier("montant", e.target.value)}
                    required
                  />
                </label>

                <label>
                  Anciennete du compte (mois)
                  <input
                    type="number"
                    value={form.anciennete}
                    onChange={(e) => modifier("anciennete", e.target.value)}
                    required
                  />
                </label>

                <label>
                  Operations sur les dernieres 24 h
                  <input
                    type="number"
                    value={form.freq_24h}
                    onChange={(e) => modifier("freq_24h", e.target.value)}
                    required
                  />
                </label>

                <div className="night">
                  <div>
                    <strong>Operation de nuit</strong>
                    <p>La transaction est-elle effectuee la nuit ?</p>
                  </div>
                  <input
                    type="checkbox"
                    checked={form.nuit}
                    onChange={(e) => modifier("nuit", e.target.checked)}
                  />
                </div>
              </div>

              <button type="submit" disabled={chargement}>
                {chargement ? "Analyse en cours..." : "Analyser la transaction"}
              </button>
            </form>
          </section>

          <section className="card results">
            <span className="step">02 / RESULTAT</span>
            <h2>Resultat de l'analyse</h2>

            {!resultat && !erreur && (
              <div className="empty">
                <div className="emptyicon">◎</div>
                <h3>En attente d'analyse</h3>
                <p>
                  Remplissez le formulaire puis cliquez sur
                  « Analyser la transaction ».
                </p>
              </div>
            )}

            {erreur && (
              <div className="error">
                <strong>Analyse impossible</strong>
                <p>{erreur}</p>
              </div>
            )}

            {resultat && (
              <div className="resultcontent">
                <div className={resultat.fraude ? "status danger" : "status safe"}>
                  {resultat.fraude ? "Fraude probable" : "Transaction normale"}
                </div>

                <div className="probability">
                  {(resultat.probabilite * 100).toFixed(2)}%
                </div>
                <p className="probabilitylabel">Probabilite estimee de fraude</p>

                <div className="bar">
                  <div
                    className={resultat.fraude ? "barfill dangerfill" : "barfill safefill"}
                    style={{ width: `${resultat.probabilite * 100}%` }}
                  />
                </div>

                <div className="details">
                  <div>
                    <span>Probabilite brute</span>
                    <strong>{resultat.probabilite}</strong>
                  </div>
                  <div>
                    <span>Version du modele</span>
                    <strong>{resultat.version_modele}</strong>
                  </div>
                  <div>
                    <span>Identifiant de requete</span>
                    <strong>{resultat.id_requete}</strong>
                  </div>
                </div>
              </div>
            )}
          </section>
        </div>

        <footer>
          Projet TP11 — Detection de fraude · React.js · FastAPI · MLflow
        </footer>
      </main>
    </div>
  );
}
