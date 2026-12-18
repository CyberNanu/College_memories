// Curated anime & real Bansal memories + Python `/api/*` with automatic static-host (Netlify) localStorage fallback
const STATE_KEY = 'nimeshjain_bansal_user_state_v2';
const LOCAL_CUSTOM_KEY = 'nimeshjain_bansal_local_custom_v1';
const LOCAL_DELETED_KEY = 'nimeshjain_bansal_local_deleted_v1';

const STATIC_BANSAL_PHOTOS = [
  {
    id: 'py-IMG-20261212-WA0022',
    title: 'BGI Campus Ground • NSS Session',
    category: 'campus',
    tagLabel: 'BANSAL CAMPUS • KOKTA',
    author: 'Nimesh Jain',
    image: 'assets/bansal-photos/IMG-20261212-WA0022.jpg',
    caption: 'Bansal Group of Institutes (Kokta, Bhopal) lawn gathering in tracksuits on 12 Dec 2026.',
    likes: 35,
    hypes: 110,
    reposts: 8
  },
  {
    id: 'py-IMG-20261217-WA0008',
    title: 'Bansal Auditorium Seminar',
    category: 'auditorium',
    tagLabel: 'REAL PHOTO • AUDITORIUM',
    author: 'Nimesh Jain',
    image: 'assets/bansal-photos/IMG-20261217-WA0008.jpg',
    caption: 'Full-house student session inside the Bansal Auditorium in navy blazers and blue shirts.',
    likes: 35,
    hypes: 130,
    reposts: 10
  },
  {
    id: 'py-IMG-20261208-WA0025',
    title: 'Fest Night • Main Stage Squad',
    category: 'fest',
    tagLabel: 'FEST NIGHT • BANSAL',
    author: 'Nimesh Jain',
    image: 'assets/bansal-photos/IMG-20261208-WA0025.jpg',
    caption: 'Standing together under the glowing green concert stage lights during college fest night.',
    likes: 35,
    hypes: 140,
    reposts: 12
  },
  {
    id: 'py-IMG-20261208-WA0046',
    title: 'Fest Lawn Crew • Candid',
    category: 'fest',
    tagLabel: 'FEST NIGHT • BANSAL',
    author: 'Nimesh Jain',
    image: 'assets/bansal-photos/IMG-20261208-WA0046.jpg',
    caption: 'Sitting on the grass with the squad soaking in the live music and evening vibes.',
    likes: 35,
    hypes: 95,
    reposts: 6
  },
  {
    id: 'py-IMG-20261208-WA0047',
    title: 'Fest Lawn Crew • Encore',
    category: 'fest',
    tagLabel: 'FEST NIGHT • BANSAL',
    author: 'Nimesh Jain',
    image: 'assets/bansal-photos/IMG-20261208-WA0047.jpg',
    caption: 'Another classic frame from the same unforgettable Bansal fest night on the ground.',
    likes: 35,
    hypes: 90,
    reposts: 5
  },
  {
    id: 'py-IMG_20250917_173635',
    title: 'College Bus Ride Selfie',
    category: 'bus',
    tagLabel: 'BUS MEMORIES • SEP 2025',
    author: 'Nimesh Jain',
    image: 'assets/bansal-photos/IMG_20250917_173635.jpg',
    caption: 'Afternoon ride home in Bansal uniform shirts and ties after a long day on campus (17 Sep 2025).',
    likes: 35,
    hypes: 115,
    reposts: 7
  },
  {
    id: 'py-Snapchat-1005369278',
    title: 'Bus Squad — My Day',
    category: 'bus',
    tagLabel: 'SNAPCHAT • BUS RIDE',
    author: 'Nimesh Jain',
    image: 'assets/bansal-photos/Snapchat-1005369278.jpg',
    caption: "Packed college bus, smiling faces, and the '- my day' caption capturing everyday college joy.",
    likes: 35,
    hypes: 105,
    reposts: 6
  }
];

const ANIME_CORE_MEMORIES = [
  {
    id: 'mem-real-canteen',
    title: 'Real Snapshot: Bansal Canteen',
    category: 'canteen',
    tagLabel: 'REAL PHOTO • BANSAL',
    author: 'Nimesh Jain',
    image: 'assets/real-bansal-canteen.webp',
    caption: 'The original photo from Bansal Canteen — blazers, backpacks, steel stools, and waiting for snacks at the counter.',
    likes: 42,
    hypes: 120,
    reposts: 9
  },
  {
    id: 'mem-anime-canteen',
    title: 'Anime Remix: Bansal Canteen',
    category: 'canteen',
    tagLabel: 'ANIME • BANSAL',
    author: 'Nimesh Jain',
    image: 'assets/anime-bansal-canteen.jpg',
    caption: 'Our real Bansal Canteen photo transformed into golden-hour Makoto Shinkai anime sunlight.',
    likes: 68,
    hypes: 240,
    reposts: 18
  },
  {
    id: 'mem-anime-auditorium',
    title: 'Anime Remix: Bansal Auditorium',
    category: 'auditorium',
    tagLabel: 'ANIME • AUDITORIUM',
    author: 'Nimesh Jain',
    image: 'assets/anime-bansal-auditorium.jpg',
    caption: 'Packed Bansal Auditorium seminar reimagined with warm anime cinema lighting and navy blazers.',
    likes: 59,
    hypes: 180,
    reposts: 14
  },
  {
    id: 'mem-campus-sunset',
    title: 'Walking Out After Last Lecture',
    category: 'campus',
    tagLabel: 'EP. 01 • CAMPUS',
    author: 'Nimesh Jain',
    image: 'assets/anime-campus-hero.jpg',
    caption: 'Sky glowing coral and violet above the courtyard when a tough week finally ended with good friends.',
    likes: 54,
    hypes: 150,
    reposts: 11
  },
  {
    id: 'mem-vibe-coding',
    title: '02:00 AM Vibe Coding Session',
    category: 'coding',
    tagLabel: 'EP. 03 • VIBE CODING',
    author: 'Nimesh Jain',
    image: 'assets/anime-vibe-coding.jpg',
    caption: 'Four laptops, one shared playlist, steaming chai, and building projects from scratch until sunrise.',
    likes: 61,
    hypes: 210,
    reposts: 16
  },
  {
    id: 'mem-farewell',
    title: 'Batch Farewell Under String Lights',
    category: 'farewell',
    tagLabel: 'EP. 04 • FAREWELL',
    author: 'Nimesh Jain',
    image: 'assets/anime-batch-farewell.jpg',
    caption: 'College blazers, polaroid prints, and promises to meet back at Bansal Canteen someday.',
    likes: 79,
    hypes: 260,
    reposts: 22
  }
];

const SCENES = {
  canteen: {
    real: 'assets/real-bansal-canteen.webp',
    anime: 'assets/anime-bansal-canteen.jpg',
    tag: '📍 BANSAL CANTEEN • FAVORITE HANGOUT',
    title: 'Steel Stools, Blazers & Endless Stories',
    desc: 'Right under the green Bansal Canteen sign, between lectures and lab submissions, this is where Nimesh Jain and friends turned 15-minute breaks into unforgettable core memories.',
    quote: '“Same steel tables, same counter window — just seen through the warm golden lens of anime nostalgia.”'
  },
  auditorium: {
    real: 'assets/real-bansal-auditorium.jpg',
    anime: 'assets/anime-bansal-auditorium.jpg',
    tag: '🎭 BANSAL AUDITORIUM • SEMINAR ARC',
    title: 'Full House in Navy Blazers & Blue Shirts',
    desc: 'Orientations, tech talks, and batch-wide events inside the Bansal Auditorium — every row packed with friends whispering jokes before the speaker starts.',
    quote: '“From the stage podium to the back row seats — every seminar felt like a pivotal anime episode.”'
  }
};

function loadUserState() {
  try {
    const parsed = JSON.parse(localStorage.getItem(STATE_KEY) || '{}');
    return {
      likes: parsed.likes || {},
      hypes: parsed.hypes || {},
      reposts: parsed.reposts || {}
    };
  } catch {
    return { likes: {}, hypes: {}, reposts: {} };
  }
}

function saveUserState() {
  localStorage.setItem(STATE_KEY, JSON.stringify(userState));
}

function loadLocalJson(key, fallback) {
  try {
    const val = JSON.parse(localStorage.getItem(key) || 'null');
    return val ?? fallback;
  } catch {
    return fallback;
  }
}

let activeFilter = 'all';
let deletedIds = new Set(loadLocalJson(LOCAL_DELETED_KEY, []));
let memories = [...loadLocalJson(LOCAL_CUSTOM_KEY, []), ...STATIC_BANSAL_PHOTOS, ...ANIME_CORE_MEMORIES]
  .filter((m) => !deletedIds.has(m.id));
let serverReactions = {};
let userState = loadUserState();

const memoryGrid = document.getElementById('memory-grid');
const memoryCountEl = document.getElementById('memory-count');
const toastEl = document.getElementById('toast-banner');
let toastTimer = null;

function showToast(msg) {
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove('show'), 2200);
}

async function fetchPythonPhotos() {
  try {
    const res = await fetch('/api/photos');
    if (!res.ok) return;
    const contentType = res.headers.get('content-type') || '';
    if (!contentType.includes('application/json')) return;
    const data = await res.json();
    if (data.reactions && typeof data.reactions === 'object') {
      serverReactions = data.reactions;
    }
    if (Array.isArray(data.deletedIds)) {
      deletedIds = new Set(data.deletedIds);
    }
    if (Array.isArray(data.photos)) {
      const visibleCore = ANIME_CORE_MEMORIES.filter((m) => !deletedIds.has(m.id));
      memories = [...data.photos, ...visibleCore];
      renderMemories();
    }
  } catch {
    // Fallback gracefully to static memories on Netlify / static hosting
  }
}

function getEffectiveCounts(mem) {
  const srv = serverReactions[mem.id] || {};
  const baseLikes = mem.likes || 0;
  const baseHypes = mem.hypes || 80;
  const baseReposts = mem.reposts || 4;
  return {
    likes: baseLikes + (srv.likes || 0),
    hypes: baseHypes + (srv.hypes || 0),
    reposts: baseReposts + (srv.reposts || 0)
  };
}

function renderMemories() {
  let list = [...memories];

  // Compute top-3 hype ranks across all memories
  const rankedIds = [...memories]
    .sort((a, b) => getEffectiveCounts(b).hypes - getEffectiveCounts(a).hypes)
    .slice(0, 3)
    .map((m) => m.id);

  if (activeFilter === 'hyped') {
    list.sort((a, b) => getEffectiveCounts(b).hypes - getEffectiveCounts(a).hypes);
  } else if (activeFilter === 'reposted') {
    list = list.filter((m) => Boolean(userState.reposts[m.id]));
  } else if (activeFilter !== 'all') {
    list = list.filter((m) => m.category === activeFilter);
  }

  memoryCountEl.textContent = `${memories.length} Memories`;

  if (list.length === 0) {
    memoryGrid.innerHTML = `
      <div style="grid-column: 1 / -1; text-align: center; padding: 2.5rem; background: rgba(22,26,58,0.6); border-radius: 18px; border: 1px dashed rgba(255,179,198,0.3);">
        <p style="color: var(--sakura); font-weight: 700; margin-bottom: 0.4rem;">No memories in this filter yet!</p>
        <p style="color: var(--text-muted); font-size: 0.92rem;">Try clicking 🔁 Repost on a memory card or "＋ Add Memory" to upload a photo.</p>
      </div>
    `;
    return;
  }

  memoryGrid.innerHTML = list.map((m) => {
    const counts = getEffectiveCounts(m);
    const isLiked = Boolean(userState.likes[m.id]);
    const isHyped = (userState.hypes[m.id] || 0) > 0;
    const isReposted = Boolean(userState.reposts[m.id]);
    const rankIdx = rankedIds.indexOf(m.id);
    const rankBadge = rankIdx !== -1
      ? `<span class="hype-rank-badge">🔥 #${rankIdx + 1} HYPED</span>`
      : '';

    return `
      <article class="polaroid-card" data-card-id="${escapeAttr(m.id)}">
        <div class="polaroid-photo" data-lightbox="${escapeAttr(m.image)}" data-title="${escapeAttr(m.title)}" data-desc="${escapeAttr(m.caption)}">
          <img src="${escapeAttr(m.image)}" alt="${escapeAttr(m.title)}" loading="lazy" />
          <span class="polaroid-tag">${escapeHtml(m.tagLabel)}</span>
        </div>
        <h3 class="polaroid-title">${escapeHtml(m.title)}</h3>
        <p class="polaroid-caption">${escapeHtml(m.caption)}</p>
        <div class="polaroid-footer">
          <div class="polaroid-meta-row">
            <span>By ${escapeHtml(m.author || 'Nimesh Jain')}</span>
            ${rankBadge}
          </div>
          <div class="yt-action-bar">
            <button class="yt-btn ${isLiked ? 'liked' : ''}" type="button" data-action="like" data-id="${escapeAttr(m.id)}" title="Like memory">
              <span>${isLiked ? '👍' : '👍'}</span>
              <span>${counts.likes}</span>
            </button>
            <button class="yt-btn yt-btn-hype ${isHyped ? 'hyped' : ''}" type="button" data-action="hype" data-id="${escapeAttr(m.id)}" title="Hype this memory (+10 Hype points)">
              <span>⚡</span>
              <span>Hype ${counts.hypes}</span>
            </button>
            <button class="yt-btn yt-btn-repost ${isReposted ? 'reposted' : ''}" type="button" data-action="repost" data-id="${escapeAttr(m.id)}" title="Repost to Nimesh Jain feed">
              <span>🔁</span>
              <span>${isReposted ? 'Reposted' : 'Repost'} ${counts.reposts}</span>
            </button>
            <button class="yt-btn yt-btn-delete" type="button" data-action="delete" data-id="${escapeAttr(m.id)}" title="Delete this memory">
              <span>🗑️</span>
              <span>Delete</span>
            </button>
          </div>
        </div>
      </article>
    `;
  }).join('') + `
    <button class="add-memory-tile" type="button" id="tile-add-memory">
      <span class="add-memory-plus">＋</span>
      <strong>Add New Memory</strong>
      <span style="font-size: 0.82rem; color: var(--text-muted); text-align: center;">Upload a Bansal photo &amp; story</span>
    </button>
  `;
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function escapeAttr(str) {
  return escapeHtml(str).replace(/'/g, '&#39;');
}

async function sendReactionToPython(id, action) {
  try {
    const res = await fetch('/api/react', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id, action })
    });
    if (res.ok) {
      const data = await res.json();
      if (data.counts) {
        serverReactions[id] = data.counts;
      }
    }
  } catch {
    // Keep client reaction responsive even if server is offline
  }
}

function spawnHypePop(buttonEl) {
  const pop = document.createElement('span');
  pop.className = 'hype-float';
  pop.textContent = '+10 HYPE ⚡';
  buttonEl.appendChild(pop);
  setTimeout(() => pop.remove(), 860);
}

// Filter buttons
document.getElementById('filter-bar').addEventListener('click', (e) => {
  const btn = e.target.closest('button[data-filter]');
  if (!btn) return;
  activeFilter = btn.dataset.filter;
  document.querySelectorAll('#filter-bar .pill-btn').forEach((b) => b.classList.remove('active'));
  btn.classList.add('active');
  renderMemories();
});

// YouTube-style Like / Hype / Repost + Lightbox clicks
document.addEventListener('click', async (e) => {
  const actionBtn = e.target.closest('button[data-action][data-id]');
  if (actionBtn) {
    const id = actionBtn.dataset.id;
    const kind = actionBtn.dataset.action;

    if (kind === 'like') {
      const nextLiked = !userState.likes[id];
      userState.likes[id] = nextLiked;
      saveUserState();
      if (!serverReactions[id]) serverReactions[id] = { likes: 0, hypes: 0, reposts: 0 };
      serverReactions[id].likes = Math.max(0, (serverReactions[id].likes || 0) + (nextLiked ? 1 : -1));
      renderMemories();
      await sendReactionToPython(id, nextLiked ? 'like' : 'unlike');
      renderMemories();
      return;
    }

    if (kind === 'hype') {
      userState.hypes[id] = (userState.hypes[id] || 0) + 1;
      saveUserState();
      if (!serverReactions[id]) serverReactions[id] = { likes: 0, hypes: 0, reposts: 0 };
      serverReactions[id].hypes = (serverReactions[id].hypes || 0) + 10;
      spawnHypePop(actionBtn);
      showToast('⚡ Hyped! +10 Hype points added');
      setTimeout(() => renderMemories(), 240);
      await sendReactionToPython(id, 'hype');
      return;
    }

    if (kind === 'repost') {
      const nextReposted = !userState.reposts[id];
      userState.reposts[id] = nextReposted;
      saveUserState();
      if (!serverReactions[id]) serverReactions[id] = { likes: 0, hypes: 0, reposts: 0 };
      serverReactions[id].reposts = Math.max(0, (serverReactions[id].reposts || 0) + (nextReposted ? 1 : -1));
      showToast(nextReposted ? '🔁 Reposted to Nimesh Jain’s memory feed!' : 'Removed repost');
      renderMemories();
      await sendReactionToPython(id, nextReposted ? 'repost' : 'unrepost');
      renderMemories();
      return;
    }

    if (kind === 'delete') {
      if (!window.confirm('Delete this memory from your Bansal wall?')) return;
      deletedIds.add(id);
      localStorage.setItem(LOCAL_DELETED_KEY, JSON.stringify([...deletedIds]));
      const localCustom = loadLocalJson(LOCAL_CUSTOM_KEY, []).filter((m) => m.id !== id);
      localStorage.setItem(LOCAL_CUSTOM_KEY, JSON.stringify(localCustom));
      memories = memories.filter((m) => m.id !== id);
      renderMemories();
      try {
        await fetch('/api/delete', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ id })
        });
      } catch {
        // Ignore on static hosting
      }
      showToast('🗑️ Memory deleted');
      return;
    }
  }

  const tileAdd = e.target.closest('#tile-add-memory');
  if (tileAdd) {
    addModal.classList.add('open');
    addModal.setAttribute('aria-hidden', 'false');
    return;
  }

  const trigger = e.target.closest('[data-lightbox]');
  if (trigger) {
    openLightbox(
      trigger.dataset.lightbox,
      trigger.dataset.title || 'Bansal Memory',
      trigger.dataset.desc || ''
    );
  }
});

// Reality <-> Anime Slider + Scene Switcher (Canteen / Auditorium)
const compareRange = document.getElementById('compare-range');
const compareAnimeWrap = document.getElementById('compare-anime-wrap');
const compareDivider = document.getElementById('compare-divider');
const compareHandle = document.getElementById('compare-handle');
const compareRealImg = document.getElementById('compare-real-img');
const compareAnimeImg = document.getElementById('compare-anime-img');
const sceneTag = document.getElementById('scene-tag');
const sceneTitle = document.getElementById('scene-title');
const sceneDesc = document.getElementById('scene-desc');
const sceneQuote = document.getElementById('scene-quote');

function setSplitPercent(pct) {
  const clamped = Math.max(0, Math.min(100, Number(pct)));
  compareRange.value = clamped;
  compareAnimeWrap.style.clipPath = `inset(0 0 0 ${clamped}%)`;
  compareDivider.style.left = `${clamped}%`;
  compareHandle.style.left = `${clamped}%`;
}

compareRange.addEventListener('input', (e) => {
  setSplitPercent(e.target.value);
  document.querySelectorAll('#split-presets .pill-btn').forEach((b) => b.classList.remove('active'));
});

document.querySelectorAll('#split-presets .pill-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#split-presets .pill-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    setSplitPercent(btn.dataset.split);
  });
});

document.getElementById('scene-switch').addEventListener('click', (e) => {
  const btn = e.target.closest('button[data-scene]');
  if (!btn) return;
  const scene = SCENES[btn.dataset.scene];
  if (!scene) return;

  document.querySelectorAll('#scene-switch .pill-btn').forEach((b) => b.classList.remove('active'));
  btn.classList.add('active');

  compareRealImg.src = scene.real;
  compareAnimeImg.src = scene.anime;
  sceneTag.textContent = scene.tag;
  sceneTitle.textContent = scene.title;
  sceneDesc.textContent = scene.desc;
  sceneQuote.textContent = scene.quote;
  setSplitPercent(52);
});

setSplitPercent(52);

// Add Memory Modal -> POST to Python `/api/upload`
const addModal = document.getElementById('add-modal');
const memoryForm = document.getElementById('memory-form');

document.getElementById('open-add-modal').addEventListener('click', () => {
  addModal.classList.add('open');
  addModal.setAttribute('aria-hidden', 'false');
});

document.getElementById('wall-add-btn').addEventListener('click', () => {
  addModal.classList.add('open');
  addModal.setAttribute('aria-hidden', 'false');
});

const wallDeleteModeBtn = document.getElementById('wall-delete-mode-btn');
wallDeleteModeBtn.addEventListener('click', () => {
  const active = memoryGrid.classList.toggle('delete-mode');
  wallDeleteModeBtn.classList.toggle('active', active);
  wallDeleteModeBtn.textContent = active ? '✓ Done Deleting' : '🗑️ Delete Memory';
  showToast(active ? 'Click Delete on any memory card to remove it' : 'Delete mode off');
});

document.getElementById('wall-restore-btn').addEventListener('click', async () => {
  deletedIds.clear();
  localStorage.removeItem(LOCAL_DELETED_KEY);
  try {
    const res = await fetch('/api/restore', { method: 'POST' });
    if (res.ok) {
      await fetchPythonPhotos();
    } else {
      memories = [...loadLocalJson(LOCAL_CUSTOM_KEY, []), ...STATIC_BANSAL_PHOTOS, ...ANIME_CORE_MEMORIES];
      renderMemories();
    }
  } catch {
    memories = [...loadLocalJson(LOCAL_CUSTOM_KEY, []), ...STATIC_BANSAL_PHOTOS, ...ANIME_CORE_MEMORIES];
    renderMemories();
  }
  showToast('↺ Restored default Bansal memories');
});

document.getElementById('close-add-modal').addEventListener('click', () => {
  addModal.classList.remove('open');
  addModal.setAttribute('aria-hidden', 'true');
});

addModal.addEventListener('click', (e) => {
  if (e.target === addModal) {
    addModal.classList.remove('open');
    addModal.setAttribute('aria-hidden', 'true');
  }
});

function readFileAsDataURL(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

memoryForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const title = document.getElementById('mem-title').value.trim();
  const category = document.getElementById('mem-category').value;
  const author = document.getElementById('mem-author').value.trim() || 'Nimesh Jain';
  const caption = document.getElementById('mem-caption').value.trim();
  const fileInput = document.getElementById('mem-photo');

  let imageData = null;
  if (fileInput.files && fileInput.files[0]) {
    try {
      imageData = await readFileAsDataURL(fileInput.files[0]);
    } catch {
      imageData = null;
    }
  }

  let savedToBackend = false;
  try {
    const res = await fetch('/api/upload', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, category, author, caption, imageData })
    });
    if (res.ok) {
      savedToBackend = true;
      await fetchPythonPhotos();
      showToast('✨ Memory saved to archive!');
    }
  } catch {
    savedToBackend = false;
  }

  if (!savedToBackend) {
    const localMem = {
      id: `local-${Date.now()}`,
      title,
      category,
      tagLabel: `${category.toUpperCase()} • BANSAL`,
      author,
      image: imageData || 'assets/anime-campus-hero.jpg',
      caption,
      likes: 1,
      hypes: 10,
      reposts: 0
    };
    const localCustom = loadLocalJson(LOCAL_CUSTOM_KEY, []);
    localCustom.unshift(localMem);
    localStorage.setItem(LOCAL_CUSTOM_KEY, JSON.stringify(localCustom));
    memories = [localMem, ...memories];
    renderMemories();
    showToast('✨ Memory saved in browser!');
  }

  memoryForm.reset();
  document.getElementById('mem-author').value = 'Nimesh Jain';
  addModal.classList.remove('open');
  addModal.setAttribute('aria-hidden', 'true');
  document.getElementById('memories').scrollIntoView({ behavior: 'smooth' });
});

// Lightbox
const lightboxModal = document.getElementById('lightbox-modal');
const lightboxImg = document.getElementById('lightbox-img');
const lightboxTitle = document.getElementById('lightbox-title');
const lightboxDesc = document.getElementById('lightbox-desc');

function openLightbox(src, title, desc) {
  lightboxImg.src = src;
  lightboxTitle.textContent = title;
  lightboxDesc.textContent = desc;
  lightboxModal.classList.add('open');
  lightboxModal.setAttribute('aria-hidden', 'false');
}

function closeLightbox() {
  lightboxModal.classList.remove('open');
  lightboxModal.setAttribute('aria-hidden', 'true');
}

document.getElementById('close-lightbox').addEventListener('click', closeLightbox);
document.getElementById('lightbox-max-btn').addEventListener('click', () => {
  const box = document.getElementById('lightbox-box');
  box.classList.toggle('max-lightbox');
  const isMax = box.classList.contains('max-lightbox');
  document.getElementById('lightbox-max-btn').textContent = isMax ? '🗗 Normal' : '⛶ Max View';
});
lightboxModal.addEventListener('click', (e) => {
  if (e.target === lightboxModal) closeLightbox();
});
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    closeLightbox();
    addModal.classList.remove('open');
  }
});

// Maximize / Fullscreen Mode
const maximizeToggle = document.getElementById('maximize-toggle');
const maximizeLabel = document.getElementById('maximize-label');

function setMaximizeMode(enable) {
  document.body.classList.toggle('max-mode', enable);
  maximizeToggle.classList.toggle('active', enable);
  maximizeLabel.textContent = enable ? 'Exit Max' : 'Maximize';

  if (enable && !document.fullscreenElement && document.documentElement.requestFullscreen) {
    document.documentElement.requestFullscreen().catch(() => {});
  } else if (!enable && document.fullscreenElement && document.exitFullscreen) {
    document.exitFullscreen().catch(() => {});
  }
}

maximizeToggle.addEventListener('click', () => {
  const next = !document.body.classList.contains('max-mode');
  setMaximizeMode(next);
  showToast(next ? '⛶ Maximum Cinema View On' : 'Returned to standard width');
});

// Sakura Petals Canvas Animation
const canvas = document.getElementById('sakura-canvas');
const ctx = canvas.getContext('2d');
let sakuraEnabled = true;
const petals = [];

function resizeCanvas() {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
}
window.addEventListener('resize', resizeCanvas);
resizeCanvas();

function createPetal() {
  return {
    x: Math.random() * canvas.width,
    y: Math.random() * -canvas.height,
    size: 6 + Math.random() * 8,
    speedY: 0.7 + Math.random() * 1.4,
    speedX: -0.4 + Math.random() * 0.9,
    rot: Math.random() * Math.PI * 2,
    rotSpeed: (Math.random() - 0.5) * 0.03,
    alpha: 0.35 + Math.random() * 0.45
  };
}

function setSakuraCount(target) {
  while (petals.length < target) {
    const p = createPetal();
    p.y = Math.random() * canvas.height;
    petals.push(p);
  }
  if (petals.length > target) {
    petals.length = target;
  }
}

setSakuraCount(34);

function animateSakura() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  if (sakuraEnabled) {
    for (const p of petals) {
      p.y += p.speedY;
      p.x += p.speedX + Math.sin(p.y * 0.012) * 0.45;
      p.rot += p.rotSpeed;

      if (p.y > canvas.height + 20) {
        p.y = -20;
        p.x = Math.random() * canvas.width;
      }

      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rot);
      ctx.globalAlpha = p.alpha;
      ctx.fillStyle = '#ffb3c6';
      ctx.beginPath();
      ctx.ellipse(0, 0, p.size, p.size * 0.55, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }
  requestAnimationFrame(animateSakura);
}
animateSakura();

const sakuraToggle = document.getElementById('sakura-toggle');
const sakuraLabel = document.getElementById('sakura-label');
sakuraToggle.addEventListener('click', () => {
  sakuraEnabled = !sakuraEnabled;
  sakuraToggle.classList.toggle('active', sakuraEnabled);
  sakuraLabel.textContent = sakuraEnabled ? 'Sakura: On' : 'Sakura: Off';
});

// Multi-Track Web Audio Anime Music Player + Volume & MAX Mode
let audioCtx = null;
let masterGain = null;
let stepTimer = null;
let musicPlaying = false;
let stepIdx = 0;

const musicToggle = document.getElementById('music-toggle');
const musicLabel = document.getElementById('music-label');
const dockPlayBtn = document.getElementById('dock-play-btn');
const trackSelect = document.getElementById('track-select');
const eqBars = document.getElementById('eq-bars');
const volumeSlider = document.getElementById('volume-slider');
const maxVibeBtn = document.getElementById('max-vibe-btn');

const ANIME_TRACKS = {
  sakura: {
    tempoMs: 420,
    chords: [
      [261.63, 329.63, 392.00, 493.88], // Cmaj7
      [220.00, 261.63, 329.63, 392.00], // Am7
      [174.61, 220.00, 261.63, 329.63], // Fmaj7
      [196.00, 246.94, 293.66, 392.00]  // G6
    ],
    melody: [523.25, 659.25, 587.33, 523.25, 440.00, 523.25, 659.25, 783.99]
  },
  canteen: {
    tempoMs: 460,
    chords: [
      [293.66, 349.23, 440.00, 523.25], // Dm7
      [196.00, 246.94, 293.66, 349.23], // G7
      [261.63, 329.63, 392.00, 493.88], // Cmaj7
      [220.00, 261.63, 329.63, 392.00]  // Am7
    ],
    melody: [587.33, 523.25, 440.00, 392.00, 440.00, 523.25, 587.33, 659.25]
  },
  coding: {
    tempoMs: 320,
    chords: [
      [220.00, 261.63, 329.63, 392.00], // Am7
      [174.61, 220.00, 261.63, 349.23], // Fmaj7
      [261.63, 329.63, 392.00, 493.88], // Cmaj7
      [196.00, 246.94, 293.66, 392.00]  // G
    ],
    melody: [440.00, 523.25, 659.25, 783.99, 659.25, 523.25, 587.33, 659.25]
  }
};

function ensureAudio() {
  if (!audioCtx) {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    masterGain = audioCtx.createGain();
    masterGain.gain.value = (Number(volumeSlider.value) / 100) * 0.45;
    masterGain.connect(audioCtx.destination);
  }
  if (audioCtx.state === 'suspended') {
    audioCtx.resume();
  }
}

function playNote(freq, duration, type, peakGain, when) {
  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, when);
  gain.gain.setValueAtTime(0.0001, when);
  gain.gain.exponentialRampToValueAtTime(peakGain, when + 0.04);
  gain.gain.exponentialRampToValueAtTime(0.0001, when + duration);
  osc.connect(gain);
  gain.connect(masterGain);
  osc.start(when);
  osc.stop(when + duration + 0.05);
}

function playSoftKick(when) {
  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();
  osc.type = 'sine';
  osc.frequency.setValueAtTime(115, when);
  osc.frequency.exponentialRampToValueAtTime(42, when + 0.14);
  gain.gain.setValueAtTime(0.32, when);
  gain.gain.exponentialRampToValueAtTime(0.0001, when + 0.18);
  osc.connect(gain);
  gain.connect(masterGain);
  osc.start(when);
  osc.stop(when + 0.2);
}

function playMusicStep() {
  if (!audioCtx || !musicPlaying) return;
  const track = ANIME_TRACKS[trackSelect.value] || ANIME_TRACKS.sakura;
  const now = audioCtx.currentTime;
  const barStep = stepIdx % 8;

  if (barStep === 0) {
    const chord = track.chords[Math.floor(stepIdx / 8) % track.chords.length];
    chord.forEach((f, i) => {
      playNote(f, (track.tempoMs / 1000) * 7.2, i % 2 === 0 ? 'triangle' : 'sine', 0.14, now + i * 0.025);
    });
    // Warm sub bass root
    playNote(chord[0] / 2, (track.tempoMs / 1000) * 6.5, 'sine', 0.22, now);
  }

  if (barStep % 4 === 0) {
    playSoftKick(now);
  }

  if (barStep % 2 === 1 || Math.random() > 0.35) {
    const melFreq = track.melody[(stepIdx + Math.floor(stepIdx / 8)) % track.melody.length];
    playNote(melFreq, (track.tempoMs / 1000) * 1.4, 'sine', 0.11, now);
  }

  stepIdx++;
}

function syncMusicUI() {
  musicToggle.classList.toggle('active', musicPlaying);
  musicLabel.textContent = musicPlaying ? 'Music: On' : 'Music: Off';
  dockPlayBtn.textContent = musicPlaying ? '❚❚' : '▶';
  eqBars.classList.toggle('playing', musicPlaying);
}

function startMusic() {
  ensureAudio();
  if (stepTimer) clearInterval(stepTimer);
  const track = ANIME_TRACKS[trackSelect.value] || ANIME_TRACKS.sakura;
  musicPlaying = true;
  syncMusicUI();
  playMusicStep();
  stepTimer = setInterval(playMusicStep, track.tempoMs);
}

function stopMusic() {
  musicPlaying = false;
  if (stepTimer) clearInterval(stepTimer);
  stepTimer = null;
  syncMusicUI();
}

function toggleMusic() {
  if (musicPlaying) {
    stopMusic();
  } else {
    startMusic();
    showToast(`🎵 Playing: ${trackSelect.options[trackSelect.selectedIndex].text}`);
  }
}

musicToggle.addEventListener('click', toggleMusic);
dockPlayBtn.addEventListener('click', toggleMusic);

trackSelect.addEventListener('change', () => {
  stepIdx = 0;
  if (musicPlaying) {
    startMusic();
    showToast(`🎵 Switched to ${trackSelect.options[trackSelect.selectedIndex].text}`);
  }
});

volumeSlider.addEventListener('input', () => {
  const val = Number(volumeSlider.value);
  if (masterGain && audioCtx) {
    masterGain.gain.setTargetAtTime((val / 100) * 0.45, audioCtx.currentTime, 0.04);
  }
  maxVibeBtn.classList.toggle('active', val === 100);
});

maxVibeBtn.addEventListener('click', () => {
  const activating = !maxVibeBtn.classList.contains('active');
  if (activating) {
    volumeSlider.value = 100;
    if (masterGain && audioCtx) {
      masterGain.gain.setTargetAtTime(0.45, audioCtx.currentTime, 0.04);
    }
    sakuraEnabled = true;
    sakuraToggle.classList.add('active');
    sakuraLabel.textContent = 'Sakura: Max';
    setSakuraCount(90);
    setMaximizeMode(true);
    if (!musicPlaying) startMusic();
    maxVibeBtn.classList.add('active');
    showToast('⚡ MAX MODE: Fullscreen, 100% Volume & Sakura Storm!');
  } else {
    volumeSlider.value = 85;
    if (masterGain && audioCtx) {
      masterGain.gain.setTargetAtTime(0.85 * 0.45, audioCtx.currentTime, 0.04);
    }
    sakuraLabel.textContent = 'Sakura: On';
    setSakuraCount(34);
    setMaximizeMode(false);
    maxVibeBtn.classList.remove('active');
    showToast('Returned to standard vibe');
  }
});

// Initial render + Python `/api/photos` fetch
renderMemories();
fetchPythonPhotos();
