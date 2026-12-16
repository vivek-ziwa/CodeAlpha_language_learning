(() => {
  const state = {
    languages: [],
    selectedLang: "en",
    categoryFilter: "",
    lessonFilter: "",
    cards: [],
    allLangCards: [],
    currentIndex: 0,
    isFlipped: false,
    progress: null,
    quiz: null,
  };

  const el = {
    languageSelect: document.getElementById("language-select"),
    openAddCardBtn: document.getElementById("open-add-card-btn"),
    bannerMastery: document.getElementById("banner-mastery"),
    bannerCards: document.getElementById("banner-cards"),
    bannerToday: document.getElementById("banner-today"),
    bannerQuizAvg: document.getElementById("banner-quiz-avg"),

    tabs: document.querySelectorAll(".tab"),
    views: document.querySelectorAll(".view"),
    pillBtns: document.querySelectorAll(".pill-btn"),
    lessonSelect: document.getElementById("lesson-select"),

    cardCounter: document.getElementById("card-counter"),
    cardStatusBadge: document.getElementById("card-status-badge"),
    flashcard: document.getElementById("flashcard"),
    flashcardFront: document.getElementById("flashcard-front"),
    flashcardBack: document.getElementById("flashcard-back"),
    cardCategoryTag: document.getElementById("card-category-tag"),
    cardLessonTag: document.getElementById("card-lesson-tag"),
    cardTerm: document.getElementById("card-term"),
    cardPronunciation: document.getElementById("card-pronunciation"),
    speakTermBtn: document.getElementById("speak-term-btn"),
    cardTranslation: document.getElementById("card-translation"),
    speakTranslationBtn: document.getElementById("speak-translation-btn"),
    cardExampleWrap: document.getElementById("card-example-wrap"),
    cardExample: document.getElementById("card-example"),
    speakExampleBtn: document.getElementById("speak-example-btn"),
    cardNotes: document.getElementById("card-notes"),
    prevCardBtn: document.getElementById("prev-card-btn"),
    flipCardBtn: document.getElementById("flip-card-btn"),
    nextCardBtn: document.getElementById("next-card-btn"),
    markLearningBtn: document.getElementById("mark-learning-btn"),
    markMasteredBtn: document.getElementById("mark-mastered-btn"),
    lessonDeckList: document.getElementById("lesson-deck-list"),

    quizCategory: document.getElementById("quiz-category"),
    startQuizBtn: document.getElementById("start-quiz-btn"),
    quizArea: document.getElementById("quiz-area"),

    categoryProgressList: document.getElementById("category-progress-list"),
    quizHistoryList: document.getElementById("quiz-history-list"),
    librarySearch: document.getElementById("library-search"),
    libraryList: document.getElementById("library-list"),

    addCardModal: document.getElementById("add-card-modal"),
    addCardForm: document.getElementById("add-card-form"),
    closeAddModal: document.getElementById("close-add-modal"),
    cancelAddBtn: document.getElementById("cancel-add-btn"),
    newCardLang: document.getElementById("new-card-lang"),
    newCardCat: document.getElementById("new-card-cat"),
    newCardTerm: document.getElementById("new-card-term"),
    newCardTranslation: document.getElementById("new-card-translation"),
    newCardPronunciation: document.getElementById("new-card-pronunciation"),
    newCardLesson: document.getElementById("new-card-lesson"),
    newCardExample: document.getElementById("new-card-example"),
    newCardNotes: document.getElementById("new-card-notes"),

    toast: document.getElementById("toast"),
  };

  function escapeHtml(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  let toastTimer = null;
  function showToast(msg, isError = false) {
    el.toast.textContent = msg;
    el.toast.classList.toggle("error", isError);
    el.toast.classList.remove("hidden");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.toast.classList.add("hidden"), 2800);
  }

  async function apiFetch(url, options = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json", ...(options.headers || {}) },
      ...options,
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.error || `Request failed (${res.status})`);
    }
    return data;
  }

  function currentLanguageObj() {
    return state.languages.find((l) => l.code === state.selectedLang) || { code: "es", name: "Spanish", speech_lang: "es-ES" };
  }

  function speakText(text, overrideLang = null) {
    if (!text) return;
    if (!("speechSynthesis" in window)) {
      showToast("Speech synthesis is not supported in this browser; use the phonetic guide.", true);
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = overrideLang || currentLanguageObj().speech_lang || "en-US";
    utterance.rate = 0.92;
    window.speechSynthesis.speak(utterance);
  }

  function switchTab(tabName) {
    el.tabs.forEach((btn) => btn.classList.toggle("active", btn.dataset.tab === tabName));
    el.views.forEach((view) => view.classList.toggle("active", view.id === `view-${tabName}`));
    if (tabName === "progress") {
      renderProgressAndLibrary();
    }
  }

  function applyCardFilters() {
    state.cards = state.allLangCards.filter((card) => {
      if (state.categoryFilter && card.category !== state.categoryFilter) return false;
      if (state.lessonFilter && card.lesson_name !== state.lessonFilter) return false;
      return true;
    });
    if (state.currentIndex >= state.cards.length) {
      state.currentIndex = 0;
    }
    state.isFlipped = false;
    renderFlashcard();
    renderLessonDeck();
  }

  function renderFlashcard() {
    const total = state.cards.length;
    if (total === 0) {
      el.cardCounter.textContent = "Card 0 of 0";
      el.cardStatusBadge.textContent = "Empty";
      el.cardStatusBadge.classList.remove("mastered");
      el.cardCategoryTag.textContent = "None";
      el.cardLessonTag.textContent = "-";
      el.cardTerm.textContent = "No cards match this filter";
      el.cardPronunciation.textContent = "Try switching category or adding a custom card.";
      el.flashcardFront.classList.remove("hidden");
      el.flashcardBack.classList.add("hidden");
      el.flipCardBtn.textContent = "Show Translation";
      return;
    }

    const card = state.cards[state.currentIndex];
    el.cardCounter.textContent = `Card ${state.currentIndex + 1} of ${total}`;
    el.cardStatusBadge.textContent = card.mastered ? "Mastered" : "Still Learning";
    el.cardStatusBadge.classList.toggle("mastered", Boolean(card.mastered));

    el.cardCategoryTag.textContent = card.category;
    el.cardLessonTag.textContent = card.lesson_name;
    el.cardTerm.textContent = card.term;
    el.cardPronunciation.textContent = card.pronunciation ? `Pronunciation: ${card.pronunciation}` : "";
    el.cardTranslation.textContent = card.translation;

    if (card.example_sentence) {
      el.cardExampleWrap.style.display = "block";
      el.cardExample.textContent = card.example_sentence;
    } else {
      el.cardExampleWrap.style.display = "none";
    }
    el.cardNotes.textContent = card.notes || "";

    el.flashcardFront.classList.toggle("hidden", state.isFlipped);
    el.flashcardBack.classList.toggle("hidden", !state.isFlipped);
    el.flipCardBtn.textContent = state.isFlipped ? "Show Front" : "Show Translation";
  }

  function renderLessonDeck() {
    if (!state.cards.length) {
      el.lessonDeckList.innerHTML = `<div class="empty-state">No cards in this filter.</div>`;
      return;
    }
    el.lessonDeckList.innerHTML = state.cards
      .map((card, idx) => {
        const active = idx === state.currentIndex ? "active" : "";
        const badge = card.mastered ? "Mastered" : "Learning";
        return `
          <button type="button" class="deck-item ${active}" data-deck-index="${idx}">
            <div class="deck-item-top">
              <span>${escapeHtml(card.category)}</span>
              <span>${badge}</span>
            </div>
            <strong>${escapeHtml(card.term)}</strong>
            <span class="sub">${escapeHtml(card.translation)}</span>
          </button>
        `;
      })
      .join("");

    el.lessonDeckList.querySelectorAll("[data-deck-index]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.currentIndex = Number(btn.dataset.deckIndex);
        state.isFlipped = false;
        renderFlashcard();
        renderLessonDeck();
      });
    });
  }

  function renderProgressSummary(progress) {
    state.progress = progress;
    el.bannerMastery.textContent = `${progress.mastery_percent}%`;
    el.bannerCards.textContent = `${progress.mastered_cards} / ${progress.total_cards}`;
    el.bannerToday.textContent = String(progress.reviewed_today);
    el.bannerQuizAvg.textContent = `${progress.avg_quiz_score}%`;
  }

  function renderProgressAndLibrary() {
    if (state.progress) {
      const cats = [
        { key: "vocabulary", label: "Vocabulary" },
        { key: "phrases", label: "Phrases" },
        { key: "grammar", label: "Grammar" },
      ];
      el.categoryProgressList.innerHTML = cats
        .map(({ key, label }) => {
          const item = state.progress.categories[key] || { total: 0, mastered: 0 };
          const pct = item.total ? Math.round((item.mastered / item.total) * 100) : 0;
          return `
            <div>
              <div class="progress-head">
                <strong>${label}</strong>
                <span>${item.mastered} / ${item.total} mastered (${pct}%)</span>
              </div>
              <div class="progress-track">
                <div class="progress-fill" style="width: ${pct}%"></div>
              </div>
            </div>
          `;
        })
        .join("");

      const quizzes = state.progress.recent_quizzes || [];
      el.quizHistoryList.innerHTML = quizzes.length
        ? quizzes
            .map(
              (q) => `
            <div class="history-row">
              <div>
                <strong>${escapeHtml(q.category.toUpperCase())} Quiz</strong>
                <div class="panel-sub">${escapeHtml(q.attempted_date)} · ${q.correct_answers}/${q.total_questions} correct</div>
              </div>
              <strong>${q.score_percent}%</strong>
            </div>
          `,
            )
            .join("")
        : `<div class="empty-state">No quizzes completed yet for this language.</div>`;
    }

    const q = el.librarySearch.value.trim().toLowerCase();
    const filtered = state.allLangCards.filter((c) => {
      if (!q) return true;
      return (
        c.term.toLowerCase().includes(q) ||
        c.translation.toLowerCase().includes(q) ||
        c.notes.toLowerCase().includes(q)
      );
    });

    el.libraryList.innerHTML = filtered.length
      ? filtered
          .map(
            (c) => `
          <div class="library-row">
            <div>
              <strong>${escapeHtml(c.term)}</strong> — ${escapeHtml(c.translation)}
              <div class="panel-sub">${escapeHtml(c.category)} · ${escapeHtml(c.lesson_name)} · ${c.mastered ? "Mastered" : "Still learning"}</div>
            </div>
            <button type="button" class="btn btn-danger-ghost btn-xs" data-delete-card="${c.id}">Delete</button>
          </div>
        `,
          )
          .join("")
      : `<div class="empty-state">No cards match your search.</div>`;

    el.libraryList.querySelectorAll("[data-delete-card]").forEach((btn) => {
      btn.addEventListener("click", () => handleDeleteCard(Number(btn.dataset.deleteCard)));
    });
  }

  async function loadLanguageData() {
    try {
      const [cardsRes, progressRes] = await Promise.all([
        apiFetch(`/api/cards?language=${encodeURIComponent(state.selectedLang)}`),
        apiFetch(`/api/progress?language=${encodeURIComponent(state.selectedLang)}`),
      ]);
      state.allLangCards = cardsRes.cards || [];
      renderProgressSummary(progressRes);
      applyCardFilters();
      if (document.getElementById("view-progress").classList.contains("active")) {
        renderProgressAndLibrary();
      }
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function handleReview(mastered) {
    if (!state.cards.length) return;
    const card = state.cards[state.currentIndex];
    try {
      const res = await apiFetch(`/api/cards/${card.id}/review`, {
        method: "POST",
        body: JSON.stringify({ mastered }),
      });
      const updated = res.card;
      state.allLangCards = state.allLangCards.map((c) => (c.id === updated.id ? updated : c));
      state.cards[state.currentIndex] = updated;
      const progressRes = await apiFetch(`/api/progress?language=${encodeURIComponent(state.selectedLang)}`);
      renderProgressSummary(progressRes);
      renderFlashcard();
      renderLessonDeck();
      showToast(mastered ? "Marked as mastered!" : "Kept in learning deck.");
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function handleDeleteCard(cardId) {
    try {
      await apiFetch(`/api/cards/${cardId}`, { method: "DELETE" });
      showToast("Card deleted.");
      await loadLanguageData();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  function shuffle(arr) {
    const copy = [...arr];
    for (let i = copy.length - 1; i > 0; i -= 1) {
      const j = Math.floor(Math.random() * (i + 1));
      [copy[i], copy[j]] = [copy[j], copy[i]];
    }
    return copy;
  }

  function startQuiz() {
    const cat = el.quizCategory.value;
    const pool = cat === "all" ? state.allLangCards : state.allLangCards.filter((c) => c.category === cat);
    if (pool.length < 2) {
      el.quizArea.innerHTML = `<div class="empty-state">Add at least 2 cards in this category to start a quiz.</div>`;
      return;
    }
    const questions = shuffle(pool).slice(0, Math.min(6, pool.length)).map((card) => {
      const distractorPool = shuffle(state.allLangCards.filter((c) => c.id !== card.id)).slice(0, 3);
      const options = shuffle([card.translation, ...distractorPool.map((d) => d.translation)]);
      return { card, options, answered: false, chosen: null };
    });

    state.quiz = {
      category: cat,
      questions,
      index: 0,
      correct: 0,
    };
    renderQuizQuestion();
  }

  function renderQuizQuestion() {
    const quiz = state.quiz;
    if (!quiz) return;
    if (quiz.index >= quiz.questions.length) {
      renderQuizSummary();
      return;
    }

    const q = quiz.questions[quiz.index];
    el.quizArea.innerHTML = `
      <div class="quiz-card">
        <div class="quiz-top">
          <span>Question ${quiz.index + 1} of ${quiz.questions.length}</span>
          <span>Score: ${quiz.correct}</span>
        </div>
        <div class="quiz-question">What does "${escapeHtml(q.card.term)}" mean?</div>
        <div class="quiz-pron">${q.card.pronunciation ? `Pronunciation: ${escapeHtml(q.card.pronunciation)}` : ""}</div>
        <div class="quiz-options">
          ${q.options
            .map(
              (opt) => `
            <button type="button" class="quiz-option" data-opt="${escapeHtml(opt)}">${escapeHtml(opt)}</button>
          `,
            )
            .join("")}
        </div>
        <div class="quiz-feedback" id="quiz-feedback">
          <button type="button" class="btn btn-audio btn-xs" id="quiz-speak-btn">Listen</button>
          <span></span>
        </div>
      </div>
    `;

    document.getElementById("quiz-speak-btn").addEventListener("click", () => speakText(q.card.term));

    el.quizArea.querySelectorAll(".quiz-option").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (q.answered) return;
        q.answered = true;
        q.chosen = btn.dataset.opt;
        const isCorrect = q.chosen === q.card.translation;
        if (isCorrect) quiz.correct += 1;

        el.quizArea.querySelectorAll(".quiz-option").forEach((optBtn) => {
          optBtn.disabled = true;
          if (optBtn.dataset.opt === q.card.translation) {
            optBtn.classList.add("correct");
          } else if (optBtn === btn && !isCorrect) {
            optBtn.classList.add("wrong");
          }
        });

        const feedback = document.getElementById("quiz-feedback");
        feedback.innerHTML = `
          <span>${isCorrect ? "Correct!" : `Correct answer: ${escapeHtml(q.card.translation)}`}</span>
          <button type="button" class="btn btn-primary btn-xs" id="quiz-next-btn">
            ${quiz.index + 1 < quiz.questions.length ? "Next Question" : "Finish Quiz"}
          </button>
        `;
        document.getElementById("quiz-next-btn").addEventListener("click", () => {
          quiz.index += 1;
          renderQuizQuestion();
        });
      });
    });
  }

  async function renderQuizSummary() {
    const quiz = state.quiz;
    const total = quiz.questions.length;
    const pct = Math.round((quiz.correct / total) * 100);

    el.quizArea.innerHTML = `
      <div class="quiz-card quiz-summary">
        <h3>You scored ${quiz.correct} / ${total} (${pct}%)</h3>
        <p class="panel-sub">Your quiz result has been saved to SQLite.</p>
        <div style="margin-top: 16px;">
          <button type="button" class="btn btn-primary" id="retake-quiz-btn">Take Another Quiz</button>
        </div>
      </div>
    `;
    document.getElementById("retake-quiz-btn").addEventListener("click", startQuiz);

    try {
      await apiFetch("/api/quizzes", {
        method: "POST",
        body: JSON.stringify({
          language_code: state.selectedLang,
          category: quiz.category,
          total_questions: total,
          correct_answers: quiz.correct,
        }),
      });
      const progressRes = await apiFetch(`/api/progress?language=${encodeURIComponent(state.selectedLang)}`);
      renderProgressSummary(progressRes);
    } catch (err) {
      showToast(err.message, true);
    }
  }

  function openAddModal() {
    el.newCardLang.value = state.selectedLang;
    el.addCardModal.classList.remove("hidden");
  }

  function closeAddModal() {
    el.addCardModal.classList.add("hidden");
  }

  async function handleCreateCard(event) {
    event.preventDefault();
    const payload = {
      language_code: el.newCardLang.value,
      category: el.newCardCat.value,
      term: el.newCardTerm.value.trim(),
      translation: el.newCardTranslation.value.trim(),
      pronunciation: el.newCardPronunciation.value.trim(),
      lesson_name: el.newCardLesson.value.trim() || "Custom",
      example_sentence: el.newCardExample.value.trim(),
      notes: el.newCardNotes.value.trim(),
    };
    try {
      await apiFetch("/api/cards", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      el.addCardForm.reset();
      el.newCardLesson.value = "Custom";
      closeAddModal();
      state.selectedLang = payload.language_code;
      el.languageSelect.value = payload.language_code;
      showToast("Custom card added!");
      await loadLanguageData();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function init() {
    try {
      const langRes = await apiFetch("/api/languages");
      state.languages = langRes.languages || [];
      const optionsHtml = state.languages
        .map((l) => `<option value="${escapeHtml(l.code)}">${escapeHtml(l.name)} (${escapeHtml(l.native_name)})</option>`)
        .join("");
      el.languageSelect.innerHTML = optionsHtml;
      el.newCardLang.innerHTML = optionsHtml;
      el.languageSelect.value = state.selectedLang;

      await loadLanguageData();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  // Events
  el.languageSelect.addEventListener("change", () => {
    state.selectedLang = el.languageSelect.value;
    state.currentIndex = 0;
    state.quiz = null;
    el.quizArea.innerHTML = `<div class="empty-state">Choose a category and click <strong>Start New Quiz</strong> to test yourself!</div>`;
    loadLanguageData();
  });

  el.tabs.forEach((btn) => btn.addEventListener("click", () => switchTab(btn.dataset.tab)));

  el.pillBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      state.categoryFilter = btn.dataset.category;
      el.pillBtns.forEach((b) => b.classList.toggle("active", b === btn));
      state.currentIndex = 0;
      applyCardFilters();
    });
  });

  el.lessonSelect.addEventListener("change", () => {
    state.lessonFilter = el.lessonSelect.value;
    state.currentIndex = 0;
    applyCardFilters();
  });

  function toggleFlip() {
    if (!state.cards.length) return;
    state.isFlipped = !state.isFlipped;
    renderFlashcard();
  }

  el.flashcard.addEventListener("click", (e) => {
    if (e.target.closest("button")) return;
    toggleFlip();
  });
  el.flipCardBtn.addEventListener("click", toggleFlip);

  el.prevCardBtn.addEventListener("click", () => {
    if (!state.cards.length) return;
    state.currentIndex = (state.currentIndex - 1 + state.cards.length) % state.cards.length;
    state.isFlipped = false;
    renderFlashcard();
    renderLessonDeck();
  });

  el.nextCardBtn.addEventListener("click", () => {
    if (!state.cards.length) return;
    state.currentIndex = (state.currentIndex + 1) % state.cards.length;
    state.isFlipped = false;
    renderFlashcard();
    renderLessonDeck();
  });

  el.speakTermBtn.addEventListener("click", () => {
    if (!state.cards.length) return;
    speakText(state.cards[state.currentIndex].term);
  });

  el.speakTranslationBtn.addEventListener("click", () => {
    if (!state.cards.length) return;
    speakText(state.cards[state.currentIndex].translation, "en-US");
  });

  el.speakExampleBtn.addEventListener("click", () => {
    if (!state.cards.length) return;
    const langOverride = state.selectedLang === "hi-en" ? "en-US" : null;
    speakText(state.cards[state.currentIndex].example_sentence, langOverride);
  });

  el.markLearningBtn.addEventListener("click", () => handleReview(false));
  el.markMasteredBtn.addEventListener("click", () => handleReview(true));
  el.startQuizBtn.addEventListener("click", startQuiz);
  el.librarySearch.addEventListener("input", renderProgressAndLibrary);

  el.openAddCardBtn.addEventListener("click", openAddModal);
  el.closeAddModal.addEventListener("click", closeAddModal);
  el.cancelAddBtn.addEventListener("click", closeAddModal);
  el.addCardModal.addEventListener("click", (e) => {
    if (e.target === el.addCardModal) closeAddModal();
  });
  el.addCardForm.addEventListener("submit", handleCreateCard);

  init();
})();
