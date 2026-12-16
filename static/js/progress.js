/**
 * Shared points/progress store (localStorage), used by the reading trail,
 * the vocabulary game, and the dashboard summary.
 */
const ZoeProgress = (() => {
  const POINTS_KEY = "zoe-points-v1";
  const READING_KEY = "zoe-reading-progress-v1"; // { [passageId]: { stars: 1-3 } }
  const VOCAB_BEST_KEY = "zoe-vocab-best-v1"; // { [categoryId]: bestScore }
  const SPEAKING_TURNS_KEY = "zoe-speaking-turns-v1";

  function readJSON(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (e) {
      return fallback;
    }
  }
  function writeJSON(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value));
    } catch (e) {
      /* storage unavailable - fail silently, app still works this session */
    }
  }

  function getPoints() {
    return parseInt(localStorage.getItem(POINTS_KEY) || "0", 10);
  }
  function addPoints(n) {
    const total = getPoints() + n;
    localStorage.setItem(POINTS_KEY, String(total));
    return total;
  }

  function getReadingProgress() {
    return readJSON(READING_KEY, {});
  }
  function markPassageComplete(passageId, stars) {
    const progress = getReadingProgress();
    const prevStars = (progress[passageId] && progress[passageId].stars) || 0;
    progress[passageId] = { stars: Math.max(prevStars, stars) };
    writeJSON(READING_KEY, progress);
  }
  function isPassageUnlocked(index, passages) {
    if (index === 0) return true;
    const progress = getReadingProgress();
    const prev = passages[index - 1];
    return !!(prev && progress[prev.id]);
  }

  function getVocabBest(categoryId) {
    const map = readJSON(VOCAB_BEST_KEY, {});
    return map[categoryId] || 0;
  }
  function setVocabBest(categoryId, score) {
    const map = readJSON(VOCAB_BEST_KEY, {});
    map[categoryId] = Math.max(map[categoryId] || 0, score);
    writeJSON(VOCAB_BEST_KEY, map);
  }

  function getSpeakingTurns() {
    return parseInt(localStorage.getItem(SPEAKING_TURNS_KEY) || "0", 10);
  }

  // Vocab topics the student has played in the points game (best score > 0).
  function getVocabPlayedCount() {
    const map = readJSON(VOCAB_BEST_KEY, {});
    return Object.values(map).filter((v) => v > 0).length;
  }

  // Exam practice sets with a result (best > 0), from exam.js's store.
  function getExamDoneCount() {
    const state = readJSON("zoe-exam-v2", {});
    return Object.values(state.sets || {}).filter((r) => r && r.best > 0).length;
  }

  function getSummary() {
    const reading = getReadingProgress();
    return {
      points: getPoints(),
      passagesCompleted: Object.keys(reading).length,
      speakingTurns: getSpeakingTurns(),
    };
  }

  // Clears all progress on THIS device/browser only (points, reading stars,
  // vocab best scores, speaking turn count). Used by the reset button on
  // parent.html.
  function resetAll() {
    [POINTS_KEY, READING_KEY, VOCAB_BEST_KEY, SPEAKING_TURNS_KEY, "zoe-exam-v1", "zoe-exam-v2", "zoe-last-activity-v1"].forEach((k) => {
      try { localStorage.removeItem(k); } catch (e) { /* ignore */ }
    });
  }

  return {
    getPoints,
    addPoints,
    getReadingProgress,
    markPassageComplete,
    isPassageUnlocked,
    getVocabBest,
    setVocabBest,
    getSpeakingTurns,
    getVocabPlayedCount,
    getExamDoneCount,
    getSummary,
    resetAll,
  };
})();
