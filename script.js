/*
 * LocalStorage key usada para persistir a coleção do usuário.
 * Guarda um objeto { <stickerId>: quantidade, ... }.
 */
const STORAGE_KEY = "album-da-copa-colecao-v1";

// Lista padrão de seleções que o catálogo gerado em memória usará
const TEAMS = [
    "Qatar",
    "Equador",
    "Senegal",
    "Holanda",
    "Inglaterra",
    "Irã",
    "Estados Unidos",
    "País de Gales",
    "Argentina",
    "Arábia Saudita",
    "México",
    "Polônia",
    "França",
    "Austrália",
    "Dinamarca",
    "Tunísia",
    "Espanha",
    "Costa Rica",
    "Alemanha",
    "Japão",
    "Bélgica",
    "Canadá",
    "Marrocos",
    "Croácia",
    "Brasil",
    "Sérvia",
    "Suíça",
    "Camarões",
    "Portugal",
    "Gana",
    "Uruguai",
    "Coreia do Sul"
];

// Paleta de cores usada para acentuar os cartões sequencialmente
const ACCENTS = [
    "#f7c948",
    "#52d273",
    "#4aa3ff",
    "#ff7a59",
    "#7df0c3",
    "#f26ea7",
    "#9f7bff",
    "#ffd166"
];

// Mapeamento de nomes de seleções para suas siglas usadas nos códigos
// Ex.: 'México' -> 'MEX'. Usado quando o catalog.json não oferece `code`.
const TEAM_SIGLAS = {
    'México': 'MEX',
    'África do Sul': 'RSA',
    'Coreia do Sul': 'KOR',
    'República Tcheca': 'CZE',
    'Canadá': 'CAN',
    'Bósnia e Herzegovina': 'BIH',
    'Catar': 'QAT',
    'Suíça': 'SUI',
    'Brasil': 'BRA',
    'Marrocos': 'MAR',
    'Haiti': 'HAI',
    'Escócia': 'SCO',
    'Estados Unidos': 'USA',
    'Paraguai': 'PAR',
    'Austrália': 'AUS',
    'Turquia': 'TUR',
    'Alemanha': 'GER',
    'Curaçao': 'CUW',
    'Costa do Marfim': 'CIV',
    'Equador': 'ECU',
    'Holanda': 'NED',
    'Japão': 'JPN',
    'Suécia': 'SWE',
    'Tunísia': 'TUN',
    'Bélgica': 'BEL',
    'Egito': 'EGY',
    'Irã': 'IRN',
    'Nova Zelândia': 'NZL',
    'Espanha': 'ESP',
    'Cabo Verde': 'CPV',
    'Arábia Saudita': 'KSA',
    'Uruguai': 'URU',
    'França': 'FRA',
    'Senegal': 'SEN',
    'Iraque': 'IRQ',
    'Noruega': 'NOR',
    'Argentina': 'ARG',
    'Argélia': 'ALG',
    'Áustria': 'AUT',
    'Jordânia': 'JOR',
    'Portugal': 'POR',
    'RD do Congo': 'COD',
    'Uzbequistão': 'UZB',
    'Colômbia': 'COL',
    'Inglaterra': 'ENG',
    'Croácia': 'CRO',
    'Gana': 'GHA',
    'Panamá': 'PAN'
};

/*
 * slugify(value) -> string
 * Normaliza uma string removendo acentos e caracteres inválidos,
 * retornando uma versão amigável para nomes de ficheiros/URLs.
 */
function slugify(value) {
    return String(value || '')
        .normalize('NFD')
        .replace(/\p{Diacritic}/gu, '')
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, '-')
        .replace(/(^-|-$)/g, '');
}

// Papéis dentro de um bloco de seleção (ordem usada ao gerar catálogo padrão)
const TEAM_ROLES = [
    "Escudo",
    "Foto oficial",
    "Técnico",
    "Jogador 01",
    "Jogador 02",
    "Jogador 03",
    "Jogador 04",
    "Jogador 05",
    "Jogador 06",
    "Jogador 07",
    "Jogador 08",
    "Jogador 09",
    "Jogador 10",
    "Jogador 11",
    "Jogador 12",
    "Jogador 13",
    "Jogador 14",
    "Jogador 15"
];

// Quantidade de itens "extras" além dos blocos de seleções
const EXTRA_COUNT = 104;
// STICKERS contém o catálogo atualmente em uso pelo app (array de objetos)
// Inicialmente é povoado pelo catálogo em memória por `buildCatalog()`;
// depois `tryLoadCatalog()` pode sobrescrever com `catalog.json` do disco.
let STICKERS = buildCatalog();

const elements = {
    grid: document.getElementById("grid"),
    emptyState: document.getElementById("emptyState"),
    searchInput: document.getElementById("searchInput"),
    resultCount: document.getElementById("resultCount"),
    collectionMeta: document.getElementById("collectionMeta"),
    ownedUnique: document.getElementById("ownedUnique"),
    missingCount: document.getElementById("missingCount"),
    repeatedCount: document.getElementById("repeatedCount"),
    extraCopies: document.getElementById("extraCopies"),
    ownedUniqueInline: document.getElementById("ownedUniqueInline"),
    missingInline: document.getElementById("missingInline"),
    repeatedInline: document.getElementById("repeatedInline"),
    totalCopiesInline: document.getElementById("totalCopiesInline"),
    // importInput removed (file chooser)
};
    

const state = {
    filter: "all",
    search: "",
    collection: loadCollection(),
    selectedTeam: null
};

// try to load an external catalog first, then bind events and render
tryLoadCatalog().then(() => {
    updateTeamOptions();
    bindEvents();
    render();
});

/*
 * updateTeamOptions()
 * Reconstrói o menu dropdown de seleções a partir de `STICKERS`.
 * Mantém a lista de times atualizada quando um catálogo externo é carregado.
 */
function updateTeamOptions() {
    const container = document.getElementById('teamDropdown');
    if (!container) return;

    // collect unique teams from current STICKERS
    const teams = Array.from(new Set(STICKERS.map(s => s.team).filter(Boolean))).sort((a, b) => a.localeCompare(b, 'pt-BR'));

    // clear previous
    container.innerHTML = '';
    const toggle = document.getElementById('teamToggleBtn');
    for (const t of teams) {
        const opt = document.createElement('button');
        opt.type = 'button';
        opt.className = 'team-item';
        opt.dataset.team = t;
        opt.textContent = t;
        container.appendChild(opt);
    }
    if (toggle) toggle.textContent = state.selectedTeam ? `Time: ${state.selectedTeam}` : 'Time: Todos';
}

/*
 * buildCatalog() -> Array
 * Gera um catálogo padrão em memória a partir de `TEAMS`, `TEAM_ROLES`
 * e `EXTRA_COUNT`. Cada item contém { id, team, title, image, accent }.
 * Usado como fallback quando `catalog.json` não está presente.
 */
function buildCatalog() {
    const catalog = [];
    let nextId = 1;

    for (const team of TEAMS) {
        const teamSlug = slugify(team);
        TEAM_ROLES.forEach((role) => {
            // default images for team: flag, logo (escudo), team photo, coach and players
            let image = null;
            const r = role.toLowerCase();
                    if (r.includes('escudo')) {
                        image = `imagens/teams/${teamSlug}-logo.svg`;
                    } else if (r.includes('foto') || r.includes('foto oficial')) {
                        image = `imagens/teams/${teamSlug}-photo.jpg`;
                    } else if (r.includes('técnico') || r.includes('tecnico')) {
                        image = `imagens/teams/${teamSlug}-coach.jpg`;
            } else if (r.includes('jogador')) {
                // extract player number from role like 'Jogador 01'
                const m = role.match(/(\d+)/);
                const num = m ? m[1].padStart(2, '0') : '01';
                        image = `imagens/teams/${teamSlug}-player-${num}.jpg`;
            } else {
                // generic fallback: team flag
                        image = `imagens/teams/${teamSlug}-flag.svg`;
            }

            catalog.push({
                id: nextId,
                team,
                title: role,
                image,
                accent: ACCENTS[(nextId - 1) % ACCENTS.length]
            });
            nextId += 1;
        });
    }

    for (let index = 1; index <= EXTRA_COUNT; index += 1) {
        catalog.push({
            id: nextId,
            team: "Extras da Copa",
            title: `Extra ${String(index).padStart(3, "0")}`,
            accent: ACCENTS[(nextId - 1) % ACCENTS.length]
        });
        nextId += 1;
    }

    // assign per-team codes like SIGLA-001
    const byTeam = {};
    for (const item of catalog) {
        const teamName = item.team || '';
        byTeam[teamName] = byTeam[teamName] || [];
        byTeam[teamName].push(item);
    }

    for (const [teamName, items] of Object.entries(byTeam)) {
        const teamCode = getTeamCode(teamName);
        items.forEach((it, idx) => {
            const seq = idx + 1;
            it.code = `${teamCode} ${seq}`;
            // ensure image fallback exists
            if (!it.image) it.image = computeDefaultImageForSticker(it);
        });
    }

    return catalog;
}


/*
 * computeDefaultImageForSticker(sticker) -> string
 * Calcula um caminho de imagem padrão para um sticker quando `image`
 * não está presente. Usa o título para decidir entre foto, escudo,
 * técnico ou jogador e constrói um path baseado no slug do time.
 */
function computeDefaultImageForSticker(sticker) {
    const teamSlug = slugify(sticker.team || (sticker.team === 'Extras da Copa' ? 'extras' : 'team'));
    const title = String(sticker.title || '').toLowerCase();
    if (title.includes('escudo')) return `imagens/teams/${teamSlug}-logo.svg`;
    if (title.includes('foto') || title.includes('foto oficial')) return `imagens/teams/${teamSlug}-photo.jpg`;
    if (title.includes('técnico') || title.includes('tecnico')) return `imagens/teams/${teamSlug}-coach.jpg`;
    if (title.includes('jogador')) {
        const m = (sticker.title.match(/(\d+)/) || [])[1] || '01';
        return `imagens/teams/${teamSlug}-player-${String(m).padStart(2, '0')}.jpg`;
    }
    return `imagens/teams/${teamSlug}-flag.svg`;
}

/*
 * loadCollection() -> Object
 * Lê do `localStorage` a coleção do usuário e retorna um map { id: qty }.
 * Retorna {} se não houver dados ou em caso de erro.
 */
function loadCollection() {
    try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (!raw) {
            return {};
        }

        const parsed = JSON.parse(raw);
        if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
            return {};
        }

        return Object.fromEntries(
            Object.entries(parsed)
                .map(([key, value]) => [key, Number(value) || 0])
                .filter(([, value]) => value > 0)
        );
    } catch {
        return {};
    }
}

// Persiste o objeto `state.collection` em localStorage
function saveCollection() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state.collection));
}

// Retorna a quantidade salva para um `sticker.id` (0 se não existir)
function getQuantity(id) {
    return Number(state.collection[id]) || 0;
}

/*
 * setQuantity(id, nextQuantity)
 * Atualiza a coleção local: se quantity == 0 remove a chave, senão salva.
 * Chama `saveCollection()` e `render()` para atualizar a UI.
 */
function setQuantity(id, nextQuantity) {
    const quantity = Math.max(0, Number(nextQuantity) || 0);

    if (quantity === 0) {
        delete state.collection[id];
    } else {
        state.collection[id] = quantity;
    }

    saveCollection();
    render();
}

// Ajusta a quantidade relativa (incrementa/decrementa) e persiste
function adjustQuantity(id, delta) {
    setQuantity(id, getQuantity(id) + delta);
}

/*
 * bindEvents()
 * Anexa todos os listeners da UI: busca, filtro de time, botões, export,
 * reset e comportamentos do dropdown (fechar ao clicar fora / Esc).
 */
function bindEvents() {
    elements.searchInput.addEventListener("input", () => {
        state.search = elements.searchInput.value.trim().toLowerCase();
        render();
    });

    const teamDropdown = document.getElementById('teamDropdown');
    const teamToggle = document.getElementById('teamToggleBtn');
    const clearTeam = document.getElementById('clearTeamFilter');
    if (teamToggle && teamDropdown) {
        teamToggle.addEventListener('click', () => {
            teamDropdown.hidden = !teamDropdown.hidden;
        });

        teamDropdown.addEventListener('click', (evt) => {
            const btn = evt.target.closest('button.team-item');
            if (!btn) return;
            const team = btn.dataset.team;
            state.selectedTeam = team;
            // update toggle label and close
            teamToggle.textContent = `Time: ${team}`;
            teamDropdown.hidden = true;
            render();
        });
    }

    // close dropdown when clicking outside or pressing Esc
    document.addEventListener('pointerdown', (evt) => {
        const teamSel = document.querySelector('.team-select');
        if (!teamSel) return;
        const dropdown = document.getElementById('teamDropdown');
        if (!dropdown || dropdown.hidden) return;
        if (!teamSel.contains(evt.target)) {
            dropdown.hidden = true;
        }
    }, true);

    document.addEventListener('keydown', (evt) => {
        if (evt.key === 'Escape') {
            const dropdown = document.getElementById('teamDropdown');
            if (dropdown && !dropdown.hidden) dropdown.hidden = true;
        }
    });

    if (clearTeam) {
        clearTeam.addEventListener('click', () => {
            state.selectedTeam = null;
            const teamToggle = document.getElementById('teamToggleBtn');
            if (teamToggle) teamToggle.textContent = 'Time: Todos';
            if (teamDropdown) for (const btn of Array.from(teamDropdown.querySelectorAll('button.team-item'))) btn.classList.remove('is-active');
            render();
        });
    }

    // only wire the main filter buttons (Todas / Possuo / Não possuo / Repetidas)
    document.querySelectorAll(".filter-group .filter-btn").forEach((button) => {
        button.addEventListener("click", () => {
            state.filter = button.dataset.filter;
            // toggle active only within the filter group
            document.querySelectorAll(".filter-group .filter-btn").forEach((item) => {
                item.classList.toggle("is-active", item === button);
            });
            render();
        });
    });

    document.getElementById("exportBtn").addEventListener("click", () => {
        const payload = {
            version: 1,
            exportedAt: new Date().toISOString(),
            collection: state.collection
        };

        const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = "album-da-copa-backup.json";
        link.click();
        URL.revokeObjectURL(url);
    });

    // import (file chooser) removed

    document.getElementById("resetBtn").addEventListener("click", () => {
        const confirmed = confirm("Deseja limpar toda a coleção local? Essa ação não pode ser desfeita.");
        if (!confirmed) {
            return;
        }

        state.collection = {};
        saveCollection();
        render();
    });

    // catalog import removed
}

/*
 * tryLoadCatalog()
 * Tentativa assíncrona de carregar `catalog.json` do servidor local.
 * Se encontrado, aplica o catálogo com `applyCatalogFromSource()`.
 * Em caso de erro, falha silenciosamente e o catálogo em memória permanece.
 */
async function tryLoadCatalog() {
    try {
        const resp = await fetch('./catalog.json?ts=' + Date.now());
        if (!resp.ok) return;
        const parsed = await resp.json();
        applyCatalogFromSource(parsed);
        console.info('Catalog loaded from ./catalog.json');
    } catch (e) {
        // ignore
    }
}

/*
 * applyCatalogFromSource(source)
 * Normaliza e aplica um catálogo externo. Aceita várias formas:
 * - array de stickers
 * - objeto com `stickers` ou `catalog` como array
 * - objeto mapeando id -> item
 * Garante ordenação por `id`, completa `code` e `image` faltantes,
 * e atualiza o seletor de times.
 */
function applyCatalogFromSource(source) {
    // Accept formats: array of objects, or object mapping id->obj
    let arr = [];
    if (Array.isArray(source)) {
        arr = source.map(normalizeSticker);
    } else if (source && typeof source === 'object') {
        // possible shape: { stickers: [...] } or id->qty mapping, so try to find array
        if (Array.isArray(source.stickers)) arr = source.stickers.map(normalizeSticker);
        else if (Array.isArray(source.catalog)) arr = source.catalog.map(normalizeSticker);
        else {
            // try object entries
            arr = Object.entries(source).map(([k, v]) => {
                if (v && typeof v === 'object' && ('title' in v || 'team' in v)) return normalizeSticker(Object.assign({ id: Number(k) }, v));
                return null;
            }).filter(Boolean);
        }
    }

    if (arr.length) {
        // ensure ids and ordering
        arr.sort((a, b) => Number(a.id) - Number(b.id));
        STICKERS = arr.map((s, i) => ({ id: Number(s.id || i + 1), team: s.team || s.country || '', title: s.title || s.name || `#${i+1}`, image: s.image || s.img || s.thumb || null, accent: s.accent || ACCENTS[i % ACCENTS.length], code: s.code || null }));
        // ensure codes and default images when missing
        const byTeam = {};
        for (const item of STICKERS) {
            const teamName = item.team || '';
            byTeam[teamName] = byTeam[teamName] || [];
            byTeam[teamName].push(item);
        }
        for (const [teamName, items] of Object.entries(byTeam)) {
            const teamCode = getTeamCode(teamName);
            items.forEach((it, idx) => {
                if (!it.code) it.code = `${teamCode} ${idx + 1}`;
                if (!it.image) it.image = computeDefaultImageForSticker(it);
            });
        }

        // refresh team selector when catalog changes
        updateTeamOptions();
    }
}

// normalizeSticker(raw) -> normalized object
// Normaliza diferentes formatos de item para o shape interno usado pela UI
function normalizeSticker(raw) {
    return {
        id: raw.id || raw.number || raw.num || raw.i || raw.index,
        title: raw.title || raw.name || raw.t || '',
        team: raw.team || raw.country || raw.group || '',
        image: raw.image || raw.img || raw.thumb || null,
        accent: raw.accent || null
    };
}

// escapeHtml(str) -> string
// Escapa caracteres especiais para evitar injeção/HTML quebrado nos templates
function escapeHtml(str) {
    if (!str) return '';
    return String(str).replace(/[&"'<>]/g, (s) => ({'&':'&amp;','"':'&quot;',"'":'&#39;','<':'&lt;','>':'&gt;'}[s]));
}

/*
 * getTeamCode(teamName) -> string
 * Retorna a sigla da equipe usando `TEAM_SIGLAS` ou tentando
 * uma correspondência normalizada; se não encontrar, gera uma sigla
 * fallback com as 3 primeiras letras alfabéticas maiúsculas.
 */
function getTeamCode(teamName) {
    if (!teamName) return 'UNK';
    // direct match
    if (TEAM_SIGLAS[teamName]) return TEAM_SIGLAS[teamName];
    // try normalized match (remove diacritics)
    const norm = String(teamName).normalize('NFD').replace(/\p{Diacritic}/gu, '');
    for (const [k, v] of Object.entries(TEAM_SIGLAS)) {
        const kn = String(k).normalize('NFD').replace(/\p{Diacritic}/gu, '');
        if (kn.toLowerCase() === norm.toLowerCase()) return v;
    }
    // fallback: use slug of name uppercased first 3 letters
    return String(teamName).replace(/[^A-Za-z]/g, '').slice(0,3).toUpperCase() || 'UNK';
}

// parseCSV(text) -> rows
// Parse simples de CSV/TSV usado por imports (linha por linha)
function parseCSV(text) {
    const lines = text.split(/\r?\n/).map(l => l.trim()).filter(Boolean);
    if (!lines.length) return [];
    const headers = lines[0].split(/,|;|\t/).map(h => h.trim().toLowerCase());
    const rows = lines.slice(1).map(line => {
        const cols = line.split(/,|;|\t/).map(c => c.trim());
        const obj = {};
        headers.forEach((h, i) => obj[h] = cols[i] || '');
        return obj;
    });
    return rows.map(r => ({ id: r.id || r.number || r.num, title: r.title || r.name, team: r.team || r.country, image: r.image || r.img }));
}

/*
 * matchesSearch(sticker) -> boolean
 * Verifica se o sticker casa com o texto de busca atual (id, time, título ou código).
 */
function matchesSearch(sticker) {
    if (!state.search) {
        return true;
    }

    const code = sticker.code || '';
    // include code both as-is and without punctuation
    const codeAlt = code.replace(/[-]/g, ' ');
    const token = `${String(sticker.id).padStart(3, "0")} ${sticker.team} ${sticker.title} ${code} ${codeAlt}`.toLowerCase();
    return token.includes(state.search);
}

// matchesFilter(sticker, quantity) -> boolean
// Filtra stickers segundo o filtro selecionado (Todas/Possuo/Não possuo/Repetidas)
function matchesFilter(sticker, quantity) {
    // if user selected a team, only show that team
    if (state.selectedTeam) {
        if (sticker.team !== state.selectedTeam) return false;
    }

    switch (state.filter) {
        case "owned":
            return quantity > 0;
        case "missing":
            return quantity === 0;
        case "repeated":
            return quantity > 1;
        default:
            return true;
    }
}

// render(): recalcula lista visível, estatísticas e renderiza o grid
function render() {
    const visible = STICKERS.filter((sticker) => {
        const quantity = getQuantity(sticker.id);
        return matchesSearch(sticker) && matchesFilter(sticker, quantity);
    });

    renderStats();
    renderGrid(visible);
}

// renderStats(): atualiza as contagens e os painéis de estatísticas
function renderStats() {
    const total = STICKERS.length;
    const ownedUnique = STICKERS.reduce((count, sticker) => count + (getQuantity(sticker.id) > 0 ? 1 : 0), 0);
    const missingCount = total - ownedUnique;
    const repeatedCount = STICKERS.reduce((count, sticker) => count + (getQuantity(sticker.id) > 1 ? 1 : 0), 0);
    const extraCopies = STICKERS.reduce((count, sticker) => {
        const quantity = getQuantity(sticker.id);
        return count + Math.max(0, quantity - 1);
    }, 0);
    const totalCopies = STICKERS.reduce((count, sticker) => count + getQuantity(sticker.id), 0);

    elements.collectionMeta.textContent = `${ownedUnique} de ${total} figurinhas marcadas.`;
    elements.ownedUnique.textContent = ownedUnique;
    elements.missingCount.textContent = missingCount;
    elements.repeatedCount.textContent = repeatedCount;
    elements.extraCopies.textContent = extraCopies;
    elements.ownedUniqueInline.textContent = ownedUnique;
    elements.missingInline.textContent = missingCount;
    elements.repeatedInline.textContent = repeatedCount;
    elements.totalCopiesInline.textContent = totalCopies;
}

// renderGrid(visible): monta os cartões visíveis e os injeta no DOM
function renderGrid(visible) {
    elements.grid.innerHTML = "";

    if (!visible.length) {
        elements.emptyState.hidden = false;
        elements.resultCount.textContent = "0 figurinhas encontradas para o filtro atual.";
        return;
    }

    elements.emptyState.hidden = true;
    elements.resultCount.textContent = `${visible.length} figurinha(s) exibida(s) de ${STICKERS.length}.`;

    const fragment = document.createDocumentFragment();

    for (const sticker of visible) {
        fragment.appendChild(createCard(sticker));
    }

    elements.grid.appendChild(fragment);
}

/*
 * createCard(sticker) -> HTMLElement
 * Constrói o elemento DOM do cartão da figurinha, com imagem, título,
 * ações (+ / -) e handlers para eventos (click, erro de imagem).
 */
function createCard(sticker) {
    const quantity = getQuantity(sticker.id);
    const card = document.createElement("article");
    card.className = `sticker ${quantity > 0 ? "is-owned" : "is-missing"} ${quantity > 1 ? "is-repeated" : ""}`;
    card.style.setProperty("--card-accent", sticker.accent);

    // prefer explicit `code` if present, otherwise compute fallback code
    const label = sticker.code || (() => {
        const siblings = STICKERS.filter(s => s.team === sticker.team);
        const seqIndex = siblings.findIndex(s => s.id === sticker.id);
        const seqNumber = seqIndex >= 0 ? seqIndex + 1 : sticker.id;
        const teamCode = getTeamCode(sticker.team);
        return `${teamCode} ${seqNumber}`;
    })();

    card.innerHTML = `
                <div class="sticker-top">
                    <span class="sticker-number">#${escapeHtml(label)}</span>
                    <span class="sticker-badge">
                        <img class="sticker-badge-flag" src="imagens/teams/${slugify(sticker.team)}-flag.svg" alt="${escapeHtml(sticker.team)}">
                        ${quantity > 1 ? '<span class="badge-text">Repetida</span>' : ''}
                    </span>
                </div>
                    <div class="sticker-media">
                        <div class="media-text">
                            <div class="media-title">${escapeHtml(sticker.title)}</div>
                            <div class="media-team">${escapeHtml(sticker.team)}</div>
                        </div>
                    </div>
                
                
                <div class="sticker-qty">
                    <strong>${quantity}</strong>
                    <span>${quantity === 1 ? 'cópia' : 'cópias'}</span>
                </div>
                <div class="sticker-actions">
                    <button class="step-btn minus" type="button" aria-label="Diminuir quantidade de ${escapeHtml(sticker.title)}">−</button>
                    <div class="stepper">
                        <button class="step-btn plus" type="button" aria-label="Adicionar uma cópia de ${escapeHtml(sticker.title)}">+</button>
                    </div>
                </div>
            `;

    card.addEventListener("click", (event) => {
        const target = event.target;
        if (target instanceof HTMLButtonElement) {
            return;
        }

        adjustQuantity(sticker.id, 1);
    });

    // if image fails to load, replace with placeholder to avoid broken icon
    const imgEl = card.querySelector('.sticker-image');
    if (imgEl) {
        imgEl.addEventListener('error', () => {
            const media = card.querySelector('.sticker-media');
            if (media) media.innerHTML = `<div class="sticker-placeholder">${escapeHtml(sticker.team || sticker.title)}</div>`;
        });
    }

    // hide badge flag if it fails to load
    const badgeImg = card.querySelector('.sticker-badge-flag');
    if (badgeImg) {
        badgeImg.addEventListener('error', () => {
            badgeImg.style.display = 'none';
        });
    }

    card.querySelector(".plus").addEventListener("click", (event) => {
        event.stopPropagation();
        adjustQuantity(sticker.id, 1);
    });

    card.querySelector(".minus").addEventListener("click", (event) => {
        event.stopPropagation();
        adjustQuantity(sticker.id, -1);
    });

    return card;
}
