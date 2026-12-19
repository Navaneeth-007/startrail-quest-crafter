'use strict';

const byId = id => document.getElementById(id);
const settings = byId('settings');
const example = JSON.parse(byId('preview').dataset.example);
const levels = ['Easy', 'Light', 'Moderate', 'Hard', 'Legendary'];
const storageKey = 'startrail.quests.v1';
let active;
let toastTimer;
let historyVersion = 0;
let bookmarks = loadBookmarks();

function notify(message) {
  clearTimeout(toastTimer);
  byId('toast').textContent = message;
  byId('toast').hidden = false;
  toastTimer = setTimeout(() => { byId('toast').hidden = true; }, 2400);
}

function loadBookmarks() {
  try {
    const list = JSON.parse(localStorage.getItem(storageKey) || '[]');
    const themes = Array.from(settings.elements.theme, input => input.value);
    return list.filter(q => q && themes.includes(q.theme) && Array.isArray(q.objectives)
      && typeof q.quest === 'string' && typeof q.title === 'string');
  } catch {
    return [];
  }
}

function updateSaveButton() {
  const saved = bookmarks.some(item => item.quest === active.quest);
  const button = byId('save');
  button.setAttribute('aria-pressed', String(saved));
  button.title = saved ? 'Remove from saved quests' : 'Save quest';
  button.setAttribute('aria-label', button.title);
  byId('count').textContent = bookmarks.length;
}

function showQuest(quest, reveal = true) {
  active = quest;
  byId('title').textContent = quest.title;
  byId('story').textContent = quest.story;
  byId('theme').textContent = quest.theme;
  byId('theme').className = quest.theme;
  byId('difficulty').textContent = 'Level ' + quest.difficulty;
  byId('source').textContent = quest.source === 'ollama' ? 'Local AI' :
    quest.quest === example.quest ? 'Example' : 'Procedural';
  byId('steps').replaceChildren(...quest.objectives.map(step => {
    const li = document.createElement('li');
    li.textContent = step;
    return li;
  }));
  byId('reward').textContent = quest.reward;
  byId('xp').textContent = (quest.difficulty * 150) + ' XP';
  byId('place').textContent = quest.location;
  updateSaveButton();
  if (reveal) {
    settings.elements.theme.value = quest.theme;
    settings.elements.difficulty.value = String(quest.difficulty);
    updateLevel();
    byId('preview').focus({preventScroll: true});
    byId('preview').scrollIntoView({block: 'nearest'});
  }
}

function showList(container, quests, empty) {
  container.replaceChildren();
  if (!quests.length) {
    const message = document.createElement('p');
    message.textContent = empty;
    container.append(message);
  }
  for (const quest of quests) {
    const open = document.createElement('button');
    const image = document.createElement('img');
    image.src = '/static/art/' + quest.theme + '.webp';
    image.alt = '';
    const info = document.createElement('small');
    info.textContent = quest.theme + ' · Lv. ' + quest.difficulty;
    open.append(image, quest.title + ' · ' + quest.location, info);
    open.onclick = () => {
      byId('saved').close();
      showQuest(quest);
    };
    container.append(open);
  }
}

async function send(path, body) {
  const options = body === undefined ? {} : {
    method: 'POST', headers: {'Content-Type': 'application/json'}, body
  };
  const response = await fetch(path, {...options, signal: AbortSignal.timeout(15000)});
  return {status: response.status, ok: response.ok, data: await response.json()};
}

async function refreshHistory() {
  const version = ++historyVersion;
  try {
    const {ok, data} = await send('/last-quests?details=1');
    if (!ok) throw new Error();
    if (version === historyVersion) {
      showList(byId('history'), data, 'Your last five quests will appear here once you generate one.');
      return data;
    }
  } catch {
    if (version === historyVersion) byId('history').textContent = 'Unable to load recent quests. Refresh to retry.';
  }
}

function updateLevel() {
  byId('level').textContent = levels[Number(settings.elements.difficulty.value) - 1];
}
settings.onchange = updateLevel;
byId('random').onclick = () => {
  for (const group of [settings.elements.theme, settings.elements.difficulty]) {
    const others = Array.from(group).filter(input => !input.checked);
    others[Math.floor(Math.random() * others.length)].checked = true;
  }
  updateLevel();
};

settings.onsubmit = async event => {
  event.preventDefault();
  const button = byId('generate');
  const error = byId('error');
  const body = JSON.stringify({
    theme: settings.elements.theme.value,
    difficulty: Number(settings.elements.difficulty.value)
  });
  error.hidden = true;
  button.querySelector('span').textContent = 'Crafting…';
  for (const control of settings.elements) control.disabled = true;
  try {
    const {ok, data} = await send('/generate-quest', body);
    if (ok) {
      showQuest(data);
      refreshHistory();
    } else {
      error.textContent = data.error;
      error.hidden = false;
    }
  } catch {
    error.textContent = 'Unable to reach the quest server. Check your connection and retry.';
    error.hidden = false;
  } finally {
    for (const control of settings.elements) control.disabled = false;
    button.querySelector('span').textContent = 'Generate quest';
  }
};

byId('save').onclick = () => {
  const remaining = bookmarks.filter(item => item.quest !== active.quest);
  const adding = remaining.length === bookmarks.length;
  if (adding) remaining.unshift(active);
  try {
    localStorage.setItem(storageKey, JSON.stringify(remaining));
    bookmarks = remaining;
    updateSaveButton();
    notify(adding ? 'Quest saved' : 'Removed from saved quests');
  } catch {
    notify('Storage unavailable. Download this quest instead.');
  }
};
byId('library').onclick = () => {
  showList(byId('bookmarks'), bookmarks, 'Use the bookmark in Quest preview to save a quest.');
  byId('saved').showModal();
};
byId('copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(active.title + '\n' + active.quest + '\nReward: ' + active.reward);
    notify('Quest copied');
  } catch {
    notify('Clipboard unavailable. Select the text or download JSON.');
  }
};
byId('download').onclick = () => {
  const file = new Blob([JSON.stringify(active, null, 2)], {type: 'application/json'});
  const link = document.createElement('a');
  link.href = URL.createObjectURL(file);
  link.download = active.title.toLowerCase().replace(/[^a-z0-9]+/g, '-') + '.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
for (const button of document.querySelectorAll('[data-close]')) {
  button.onclick = () => button.closest('dialog').close();
}

// Keep the raw request editable so designers can see real server validation.
const examples = [
  {theme: 'adventure', difficulty: 3}, {theme: 'mystery', difficulty: 2},
  {theme: 'unknown', difficulty: 6}, {theme: '', difficulty: ''}
];
const preset = byId('preset');
const payload = byId('payload');
function selectExample() {
  const body = examples[preset.selectedIndex];
  payload.hidden = !body;
  payload.value = body ? JSON.stringify(body, null, 2) : '';
  byId('endpoint').textContent = body ? 'POST /generate-quest' : 'GET /last-quests';
  byId('response').hidden = true;
  byId('status').textContent = '';
}
preset.onchange = selectExample;
byId('explore').onclick = () => {
  selectExample();
  byId('api').showModal();
};
byId('request').onsubmit = async event => {
  event.preventDefault();
  const submit = event.currentTarget.querySelector('button');
  submit.disabled = preset.disabled = payload.disabled = true;
  byId('status').textContent = 'Sending…';
  const output = byId('response');
  output.hidden = true;
  try {
    const result = payload.hidden ? await send('/last-quests') : await send('/generate-quest', payload.value);
    byId('status').textContent = 'HTTP ' + result.status;
    output.textContent = JSON.stringify(result.data, null, 2);
    output.hidden = false;
    output.scrollTop = 0;
    if (result.ok && !payload.hidden) {
      showQuest(result.data, false);
      refreshHistory();
    }
  } catch {
    byId('status').textContent = 'No response. Check that the server is running.';
  } finally {
    submit.disabled = preset.disabled = payload.disabled = false;
  }
};

showQuest(example, false);
refreshHistory().then(history => {
  if (history?.length && active === example) showQuest(history[0], false);
});
