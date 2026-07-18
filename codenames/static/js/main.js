(function () {
  const dataEl = document.getElementById("room-data");
  const code = dataEl.dataset.code;
  const name = dataEl.dataset.name;

  const socket = io();
  let latestState = null;
  let timerInterval = null;

  socket.on("connect", () => {
    socket.emit("join", { code, name });
  });

  socket.on("state", (state) => {
    latestState = state;
    render(state);
  });

  socket.on("error", (payload) => {
    showToast(payload.message);
  });

  // ---------------- Rendering ----------------
  function render(state) {
    const you = state.players.find((p) => p.sid === state.you);
    renderTeamPanel(state, "blue", you);
    renderTeamPanel(state, "red", you);
    renderRemaining(state);
    renderLobbyControls(state, you);
    renderTurnIndicator(state);
    renderTimer(state);
    renderClueArea(state, you);
    renderBoard(state, you);
    renderGuessControls(state, you);
    renderWinBanner(state);
    renderLog(state);
  }

  function el(tag, opts) {
    const node = document.createElement(tag);
    opts = opts || {};
    if (opts.className) node.className = opts.className;
    if (opts.text !== undefined) node.textContent = opts.text;
    return node;
  }

  function renderTeamPanel(state, team, you) {
    const list = document.getElementById(`${team}-players`);
    list.innerHTML = "";
    state.players
      .filter((p) => p.team === team)
      .forEach((p) => {
        const li = el("li");
        const nameSpan = el("span", { text: p.name });
        li.appendChild(nameSpan);
        if (p.sid === state.you) {
          li.appendChild(el("span", { className: "you-tag", text: "you" }));
        }
        if (p.role) {
          li.appendChild(el("span", { className: "role-tag", text: p.role }));
        }
        list.appendChild(li);
      });

    document.querySelectorAll(`[data-action="join-team"][data-team="${team}"]`).forEach((btn) => {
      btn.classList.toggle("active", you && you.team === team);
      btn.disabled = state.status !== "lobby";
    });
  }

  function renderRemaining(state) {
    ["red", "blue"].forEach((team) => {
      const badge = document.getElementById(`${team}-remaining`);
      if (state.status === "lobby") {
        badge.textContent = "";
      } else {
        badge.textContent = state.remaining[team];
      }
    });
  }

  function renderLobbyControls(state, you) {
    const panel = document.getElementById("lobby-controls");
    const startBtn = document.getElementById("start-game-btn");
    const hint = document.getElementById("lobby-hint");

    document.querySelectorAll('[data-action="join-role"]').forEach((btn) => {
      btn.disabled = state.status !== "lobby" || !you || !you.team;
      btn.classList.toggle("active", !!you && you.role === btn.dataset.role);
    });

    if (state.status !== "lobby") {
      panel.classList.add("hidden");
      return;
    }
    panel.classList.remove("hidden");

    const isHost = state.hostSid === state.you;
    startBtn.classList.toggle("hidden", !isHost);
    startBtn.disabled = !state.canStart;

    if (!you || !you.team) {
      hint.textContent = "Join the red or blue team to get started.";
    } else if (!you.role) {
      hint.textContent = "Pick a role: spymaster or operative.";
    } else if (!state.canStart) {
      hint.textContent = "Each team needs one spymaster and at least one operative.";
    } else if (isHost) {
      hint.textContent = "Ready! Click Start Game.";
    } else {
      hint.textContent = "Waiting for the host to start the game.";
    }
  }

  function renderTurnIndicator(state) {
    const indicator = document.getElementById("turn-indicator");
    indicator.classList.remove("red-turn", "blue-turn");
    if (state.status === "playing") {
      indicator.textContent =
        `${capitalize(state.turnTeam)} team's turn` +
        (state.phase === "clue" ? " (giving clue)" : " (guessing)");
      indicator.classList.add(`${state.turnTeam}-turn`);
    } else if (state.status === "ended") {
      indicator.textContent = "Game over";
    } else {
      indicator.textContent = "Waiting in lobby";
    }
  }

  function renderTimer(state) {
    clearInterval(timerInterval);
    const timerEl = document.getElementById("timer");
    if (state.status !== "playing" || !state.turnDeadline) {
      timerEl.textContent = "";
      return;
    }
    const update = () => {
      const remaining = Math.max(0, Math.round(state.turnDeadline - Date.now() / 1000));
      const mins = Math.floor(remaining / 60);
      const secs = remaining % 60;
      timerEl.textContent = `${mins}:${String(secs).padStart(2, "0")}`;
      timerEl.classList.toggle("low", remaining <= 15);
    };
    update();
    timerInterval = setInterval(update, 500);
  }

  function renderClueArea(state, you) {
    const area = document.getElementById("clue-area");
    area.innerHTML = "";

    if (state.status !== "playing") {
      area.appendChild(el("p", { className: "hint", text: "The board will appear here once the game starts." }));
      return;
    }

    const youAreActiveSpymaster =
      you && you.team === state.turnTeam && you.role === "spymaster";

    if (state.phase === "clue") {
      if (youAreActiveSpymaster) {
        const form = document.createElement("form");
        form.id = "clue-form";
        const wordInput = el("input");
        wordInput.type = "text";
        wordInput.placeholder = "Clue word";
        wordInput.maxLength = 40;
        wordInput.required = true;
        const numberInput = el("input");
        numberInput.type = "number";
        numberInput.min = 0;
        numberInput.max = 9;
        numberInput.placeholder = "#";
        numberInput.required = true;
        const submitBtn = el("button", { className: "btn btn-primary", text: "Give Clue" });
        submitBtn.type = "submit";
        form.append(wordInput, numberInput, submitBtn);
        form.addEventListener("submit", (evt) => {
          evt.preventDefault();
          socket.emit("give_clue", { word: wordInput.value, number: Number(numberInput.value) });
        });
        area.appendChild(form);
      } else {
        area.appendChild(
          el("p", {
            className: "hint",
            text: `Waiting for the ${capitalize(state.turnTeam)} spymaster to give a clue...`,
          })
        );
      }
    } else if (state.phase === "guess" && state.clue) {
      area.appendChild(el("span", { className: "clue-word", text: state.clue.word }));
      area.appendChild(
        el("span", { className: "clue-number", text: state.clue.unlimited ? "∞" : state.clue.number })
      );
      area.appendChild(
        el("span", {
          className: "hint",
          text: `${state.clue.guesses_left} guess${state.clue.guesses_left === 1 ? "" : "es"} left`,
        })
      );
    }
  }

  function renderBoard(state, you) {
    const board = document.getElementById("board");
    board.innerHTML = "";
    if (state.status === "lobby" || !state.board.length) {
      return;
    }
    const canGuess =
      state.status === "playing" &&
      state.phase === "guess" &&
      you &&
      you.team === state.turnTeam &&
      you.role === "operative";

    state.board.forEach((card, index) => {
      const cardEl = el("div", { className: "card", text: card.word });
      if (card.revealed) {
        cardEl.classList.add("revealed", `color-${card.color}`);
        cardEl.classList.add("no-click");
      } else {
        if (card.color) {
          cardEl.classList.add(`hint-${card.color}`);
        }
        if (canGuess) {
          cardEl.addEventListener("click", () => socket.emit("reveal_card", { index }));
        } else {
          cardEl.classList.add("no-click");
        }
      }
      board.appendChild(cardEl);
    });
  }

  function renderGuessControls(state, you) {
    const controls = document.getElementById("guess-controls");
    const canEndTurn =
      state.status === "playing" &&
      state.phase === "guess" &&
      you &&
      you.team === state.turnTeam;
    controls.classList.toggle("hidden", !canEndTurn);
  }

  function renderWinBanner(state) {
    const banner = document.getElementById("win-banner");
    if (state.status !== "ended") {
      banner.classList.add("hidden");
      return;
    }
    banner.classList.remove("hidden");
    const msg = document.getElementById("win-message");
    if (state.winReason === "assassin") {
      msg.textContent = `${capitalize(state.winner)} team wins — the other team hit the assassin!`;
    } else {
      msg.textContent = `${capitalize(state.winner)} team wins — they found all their words!`;
    }
    const restartBtn = document.getElementById("restart-btn");
    restartBtn.classList.toggle("hidden", state.hostSid !== state.you);
  }

  function renderLog(state) {
    const list = document.getElementById("log-list");
    list.innerHTML = "";
    state.log.forEach((entry) => {
      list.appendChild(el("li", { text: entry }));
    });
    list.scrollTop = list.scrollHeight;
  }

  function capitalize(s) {
    return s ? s.charAt(0).toUpperCase() + s.slice(1) : s;
  }

  let toastTimeout = null;
  function showToast(message) {
    const toast = document.getElementById("toast");
    toast.textContent = message;
    toast.classList.remove("hidden");
    clearTimeout(toastTimeout);
    toastTimeout = setTimeout(() => toast.classList.add("hidden"), 3500);
  }

  // ---------------- Static button wiring ----------------
  document.querySelectorAll('[data-action="join-team"]').forEach((btn) => {
    btn.addEventListener("click", () => socket.emit("set_team", { team: btn.dataset.team }));
  });
  document.querySelectorAll('[data-action="join-role"]').forEach((btn) => {
    btn.addEventListener("click", () => socket.emit("set_role", { role: btn.dataset.role }));
  });
  document.getElementById("start-game-btn").addEventListener("click", () => socket.emit("start_game"));
  document.getElementById("restart-btn").addEventListener("click", () => socket.emit("restart_game"));
  document.getElementById("end-turn-btn").addEventListener("click", () => socket.emit("end_turn"));
})();
