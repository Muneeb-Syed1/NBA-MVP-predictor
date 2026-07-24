"use client";

import { useEffect, useMemo, useState } from "react";

type Candidate = {
  predictedRank: number;
  actualRank: number;
  player: string;
  team: string;
  prediction: number;
  share: number;
  points: number;
  rebounds: number;
  assists: number;
  wins: number;
};

type Season = {
  year: number;
  label: string;
  ap5: number;
  predictedMvp: string;
  actualMvp: string;
  winnerCorrect: boolean;
  actualMvpPredictedRank: number;
  candidates: Candidate[];
};

type DashboardData = {
  generatedThrough: number;
  metrics: {
    meanAp5: number;
    winnerAccuracy: number;
    top3Coverage: number;
    seasonsTested: number;
  };
  seasons: Season[];
};

const percent = (value: number) => `${Math.round(value * 100)}%`;

export default function Home() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [year, setYear] = useState(2026);

  useEffect(() => {
    fetch("/data.json")
      .then((response) => response.json())
      .then((payload: DashboardData) => {
        setData(payload);
        setYear(payload.generatedThrough);
      });
  }, []);

  const season = data?.seasons.find((item) => item.year === year);
  const trend = useMemo(
    () => data?.seasons.slice(0, 10).reverse() ?? [],
    [data],
  );

  if (!data || !season) {
    return (
      <main className="loading-shell">
        <p>Loading the MVP model…</p>
      </main>
    );
  }

  const maxPrediction = Math.max(...season.candidates.map((candidate) => candidate.prediction));

  return (
    <main>
      <header className="topbar">
        <a className="brand" href="#top" aria-label="The MVP Model home">
          <span className="brand-mark">M</span>
          <span>THE MVP MODEL</span>
        </a>
        <div className="header-meta">
          <span>1991–{data.generatedThrough}</span>
          <a href="https://github.com/Muneeb-Syed1/NBA-MVP-predictor">VIEW SOURCE ↗</a>
        </div>
      </header>

      <section className="hero" id="top">
        <div className="hero-copy">
          <p className="eyebrow">NBA AWARD FORECASTING / ROLLING BACKTEST</p>
          <h1>WHO LOOKED<br />LIKE THE MVP?</h1>
          <p className="dek">
            A season-by-season model of MVP vote share, built from player production,
            team success, and historical voting behavior.
          </p>
        </div>
        <div className="hero-control">
          <label htmlFor="season">EXPLORE SEASON</label>
          <select id="season" value={year} onChange={(event) => setYear(Number(event.target.value))}>
            {data.seasons.map((item) => (
              <option key={item.year} value={item.year}>{item.label}</option>
            ))}
          </select>
          <div className="season-stamp">{season.label}</div>
        </div>
      </section>

      <section className="verdict-grid" aria-label={`${season.label} result`}>
        <article className="verdict predicted">
          <p>MODEL FAVORITE</p>
          <span className="rank-number">01</span>
          <h2>{season.predictedMvp}</h2>
          <span className="verdict-note">Highest predicted vote share</span>
        </article>
        <article className="verdict actual">
          <p>ACTUAL WINNER</p>
          <span className="ball-dot" aria-hidden="true" />
          <h2>{season.actualMvp}</h2>
          <span className="verdict-note">
            {season.winnerCorrect
              ? "The model called it"
              : `Ranked #${season.actualMvpPredictedRank} by the model`}
          </span>
        </article>
      </section>

      <section className="metrics" aria-label="Model performance">
        <article>
          <span className="metric-value">{data.metrics.meanAp5.toFixed(3)}</span>
          <span className="metric-label">MEAN AP@5</span>
          <p>Quality of the predicted top-five ranking.</p>
        </article>
        <article>
          <span className="metric-value">{percent(data.metrics.top3Coverage)}</span>
          <span className="metric-label">TOP-3 COVERAGE</span>
          <p>The real MVP lands in the model&apos;s top three.</p>
        </article>
        <article>
          <span className="metric-value">{percent(data.metrics.winnerAccuracy)}</span>
          <span className="metric-label">EXACT WINNER</span>
          <p>The model&apos;s #1 matches the actual MVP.</p>
        </article>
        <article>
          <span className="metric-value">{data.metrics.seasonsTested}</span>
          <span className="metric-label">SEASONS TESTED</span>
          <p>Every result trains only on earlier seasons.</p>
        </article>
      </section>

      <section className="ranking-section">
        <div className="section-heading">
          <div>
            <p className="eyebrow">MODEL BOARD / {season.label}</p>
            <h2>TOP 10 CANDIDATES</h2>
          </div>
          <div className="legend">
            <span><i className="model-key" />MODEL SCORE</span>
            <span><i className="actual-key" />ACTUAL VOTE SHARE</span>
          </div>
        </div>
        <div className="candidate-table">
          <div className="table-row table-head">
            <span>RK</span><span>PLAYER</span><span>PRODUCTION</span><span>TEAM</span><span>SCORE</span>
          </div>
          {season.candidates.map((candidate) => (
            <article
              className={`table-row ${candidate.player === season.actualMvp ? "is-winner" : ""}`}
              key={candidate.player}
            >
              <span className="candidate-rank">{String(candidate.predictedRank).padStart(2, "0")}</span>
              <div className="player-cell">
                <strong>{candidate.player}</strong>
                <span>{candidate.team} · ACTUAL #{candidate.actualRank}</span>
              </div>
              <span className="production">
                {candidate.points} PTS&nbsp;&nbsp; {candidate.rebounds} REB&nbsp;&nbsp; {candidate.assists} AST
              </span>
              <span className="team-record">{candidate.wins} WINS</span>
              <div className="score-cell">
                <div className="score-track">
                  <span
                    className="score-model"
                    style={{ width: `${(candidate.prediction / maxPrediction) * 100}%` }}
                  />
                  <span
                    className="score-actual"
                    style={{ width: `${candidate.share * 100}%` }}
                  />
                </div>
                <span>{candidate.prediction.toFixed(3)}</span>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="lower-grid">
        <article className="trend-card">
          <div className="section-heading compact">
            <div>
              <p className="eyebrow">RECENT FORM</p>
              <h2>AP@5 BY SEASON</h2>
            </div>
            <span className="big-number">{season.ap5.toFixed(3)}</span>
          </div>
          <div className="trend-chart" aria-label="AP at 5 over the last ten seasons">
            {trend.map((item) => (
              <div className="trend-column" key={item.year}>
                <span className="trend-value">{item.ap5.toFixed(2)}</span>
                <div className="trend-track">
                  <span style={{ height: `${item.ap5 * 100}%` }} />
                </div>
                <span className="trend-year">{String(item.year).slice(-2)}</span>
              </div>
            ))}
          </div>
        </article>

        <article className="method-card">
          <p className="eyebrow">HOW TO READ THIS</p>
          <h2>A RANKING MODEL,<br />NOT A CRYSTAL BALL.</h2>
          <p>
            The model estimates vote share with ridge regression. It learns from
            box-score production, team record, era-normalized stats, and
            within-season candidate profiles.
          </p>
          <p>
            AP@5 rewards getting the contenders in the right neighborhood. Exact
            winner accuracy is shown separately so the project never overclaims.
          </p>
          <div className="method-tags">
            <span>PYTHON</span><span>PANDAS</span><span>NUMPY</span><span>ROLLING BACKTEST</span>
          </div>
        </article>
      </section>

      <footer>
        <span>DATA: BASKETBALL REFERENCE</span>
        <span>BUILT BY MUNEEB SYED</span>
        <span>UPDATED THROUGH {data.generatedThrough - 1}–{String(data.generatedThrough).slice(-2)}</span>
      </footer>
    </main>
  );
}
