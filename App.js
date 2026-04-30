import React, { useState } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Navbar from './components/Navbar';
import HomePage from './components/HomePage';
import ResultsPage from './components/ResultsPage';
import HistoryPage from './components/HistoryPage';
import './App.css';

export default function App() {
  const [analysisData, setAnalysisData] = useState(null);

  return (
    <BrowserRouter>
      <div className="app-shell">
        <Navbar />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<HomePage onAnalysis={setAnalysisData} />} />
            <Route path="/results" element={<ResultsPage data={analysisData} />} />
            <Route path="/history" element={<HistoryPage />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
