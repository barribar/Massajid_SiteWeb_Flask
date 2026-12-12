import html
import json
import os
import re
import sqlite3
from urllib.parse import quote

IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.webp', '.gif')
GITHUB_RAW_BASE = "https://raw.githubusercontent.com/barribar/massajid_images/main/images"

# Charger les données depuis SQLite avec la jointure complète :
# Masjid -> Prefecture -> Province -> Region
conn = sqlite3.connect('massajid.db')
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

all_masjids = [dict(m) for m in cursor.execute("""
    SELECT m.*,
           pr.nomFr as prefecture_nomFr,
           pr.nomAr as prefecture_nomAr,
           p.nomFr as province_nomFr,
           p.nomAr as province_nomAr,
           r.nomFr as region_nomFr,
           r.nomAr as region_nomAr
    FROM massajid_app_masjid m
    LEFT JOIN massajid_app_prefectures pr ON m.prefecture_id = pr.id
    LEFT JOIN massajid_app_provinces p ON pr.province_id = p.id
    LEFT JOIN massajid_app_regions r ON p.region_id = r.id
""").fetchall()]

images_by_masjid = {}
for row in cursor.execute("SELECT masjid_id, njpg FROM massajid_app_images ORDER BY id").fetchall():
    name = (row['njpg'] or '').strip()
    if not name or name.lower().endswith('.txt'):
        continue
    images_by_masjid.setdefault(row['masjid_id'], []).append(name)

conn.close()


def normalize_image_dir(image_dir):
    norm = (image_dir or '').replace('\\', '/').strip('/')
    if norm.lower().startswith('images/'):
        norm = norm[len('images/'):]
    return norm


def build_github_image_url(image_dir, name):
    rel_dir = normalize_image_dir(image_dir)
    filename = name if name.lower().endswith(IMAGE_EXTENSIONS) else f"{name}.jpg"
    rel_path = f"{rel_dir}/{filename}" if rel_dir else filename
    return f"{GITHUB_RAW_BASE}/{quote(rel_path, safe='/')}"


def build_image_urls(image_dir, names):
    urls = []
    seen = set()
    for name in names:
        url = build_github_image_url(image_dir, name)
        if url not in seen:
            seen.add(url)
            urls.append(url)
    fallback_url = build_github_image_url(image_dir, '01')
    if fallback_url not in seen:
        urls.append(fallback_url)
    return urls


for m in all_masjids:
    m['province_nomFr'] = m['province_nomFr'] or 'Inconnu'
    m['region_nomFr'] = m['region_nomFr'] or 'Inconnu'

html_start = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Massajid du Maroc - Annuaire officiel</title>
    <link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Source+Sans+3:wght@400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <link rel="stylesheet" href="static/theme.css">
</head>
<body>
    <header class="hero">
        <div class="hero-arch">
            <h1 lang="ar" dir="rtl">دليل مساجد المغرب</h1>
            <p class="hero-fr">Massajid du Maroc</p>
            <p class="hero-sub">Découvrez le patrimoine architectural et spirituel des mosquées du Royaume</p>
        </div>
    </header>
    <div class="container">
        <div class="filters-section">
            <div class="search-box"><i class="fas fa-search"></i><input type="text" id="searchInput" placeholder="Rechercher par nom, ville, quartier..." oninput="filterMasjids()"></div>
            <div class="filter-select"><select id="regionFilter" onchange="filterMasjids()"><option value="">Toutes les régions</option>"""

regions_list = sorted(set(m['region_nomFr'] for m in all_masjids if m['region_nomFr']))
for reg in regions_list:
    esc_reg = html.escape(reg, quote=True)
    html_start += f'<option value="{esc_reg}">{esc_reg}</option>'

html_start += '</select></div></div><div class="stats-bar" id="resultsCount"></div><div class="masjids-grid" id="masjidsGrid">'

cards_html = ""
for m in all_masjids:
    iframe_raw = m['iframe'] or ''
    src_match = re.search(r'src=["\']([^"\']+)["\']', iframe_raw, re.IGNORECASE)
    map_src = src_match.group(1) if src_match else ''

    img_names = images_by_masjid.get(m['id'], [])
    img_urls = build_image_urls(m['image_dir'], img_names)
    img_count = len(img_names)

    map_btn = '<button type="button" class="map-btn" onclick="loadMap(this)"><i class="fas fa-map-marked-alt"></i> Afficher la carte</button>' if map_src else ''
    img_btn = f'<button type="button" class="map-btn map-btn-img" onclick="loadImages(this)"><i class="fas fa-images"></i> Afficher images ({img_count})</button>' if img_urls else ''
    if map_btn or img_btn:
        media_block = f'<div class="media-actions">{map_btn}{img_btn}</div>'
    else:
        media_block = '<div class="empty" style="padding: 4.5rem 1rem;">Média non disponible</div>'

    quartier_div = f'<div class="info-row"><i class="fas fa-city"></i><span>{html.escape(m["quartier"])}</span></div>' if m['quartier'] else ''
    adresse_div = f'<div class="info-row"><i class="fas fa-map-pin"></i><span>{html.escape(m["adresse"])}</span></div>' if m['adresse'] else ''
    comment_div = f'<div class="comment-box">{html.escape(m["commentaire"])}</div>' if m['commentaire'] else ''

    pos_link = f'<a href="{html.escape(m["position"], quote=True)}" target="_blank" rel="noopener" class="btn"><i class="fas fa-directions"></i> Itinéraire</a>' if m['position'] else ''
    fb_link = f'<a href="{html.escape(m["facebook_url"], quote=True)}" target="_blank" rel="noopener" class="btn btn-fb"><i class="fab fa-facebook"></i> Facebook</a>' if m['facebook_url'] else ''

    search_blob = f"{m['nomFr'] or ''} {m['nomAr'] or ''} {m['quartier'] or ''} {m['province_nomFr'] or ''} {m['region_nomFr'] or ''}".lower()
    pref_badge = (
        f'<span class="badge">{html.escape(m["prefecture_nomFr"])}</span>'
        if m.get('prefecture_nomFr') and m['prefecture_nomFr'] != m['province_nomFr']
        else ''
    )

    cards_html += f"""
    <div class="masjid-card" data-search="{html.escape(search_blob, quote=True)}" data-region="{html.escape(m['region_nomFr'], quote=True)}">
        <div class="masjid-header">
            <h3>{html.escape(m['nomFr'] or '')}</h3>
            <h4>{html.escape(m['nomAr'] or '')}</h4>
            <span class="badge">{html.escape(m['province_nomFr'])}</span>
            {pref_badge}
            <span class="badge">{html.escape(m['region_nomFr'])}</span>
        </div>
        <div class="masjid-body">
            {quartier_div}
            {adresse_div}
            {comment_div}
        </div>
        <div class="map-container" data-map-src="{html.escape(map_src, quote=True)}" data-masjid-name="{html.escape(m['nomFr'] or '', quote=True)}" data-img-count="{img_count}" data-images="{html.escape(json.dumps(img_urls, ensure_ascii=False), quote=True)}">{media_block}</div>
        <div class="card-footer">{pos_link}{fb_link}</div>
    </div>"""

html_end = """
        </div>
        <div class="empty" id="emptyState" style="display:none;">Aucune mosquée ne correspond à votre recherche.</div>
    </div>
    <footer><p>&copy; 2026 Massajid du Maroc — Patrimoine spirituel et architectural du Royaume</p></footer>

    <div class="lightbox" id="imageLightbox" onclick="if (event.target === this) closeLightbox()">
        <button type="button" class="lightbox-close" onclick="closeLightbox()"><i class="fas fa-times"></i> Fermer</button>
        <div class="lightbox-inner">
            <img id="lightboxImg" src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" alt="Aperçu de la mosquée">
            <div class="lightbox-caption" id="lightboxCaption"></div>
        </div>
    </div>

    <script>
        function escapeHtml(str) {
            if (!str) return '';
            return String(str)
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;');
        }

        function renderMediaActions(container) {
            const mapSrc = container.getAttribute('data-map-src') || '';
            const imgCount = Number(container.getAttribute('data-img-count') || 0);
            const mapBtn = mapSrc
                ? `<button type="button" class="map-btn" onclick="loadMap(this)"><i class="fas fa-map-marked-alt"></i> Afficher la carte</button>`
                : '';
            const imgBtn = imgCount > 0
                ? `<button type="button" class="map-btn map-btn-img" onclick="loadImages(this)"><i class="fas fa-images"></i> Afficher images (${imgCount})</button>`
                : '';
            if (!mapBtn && !imgBtn) {
                container.innerHTML = `<div class="empty" style="padding: 4.5rem 1rem;">Média non disponible</div>`;
                return;
            }
            container.innerHTML = `<div class="media-actions">${mapBtn}${imgBtn}</div>`;
        }

        function loadMap(button) {
            const container = button.closest('.map-container');
            const src = container?.getAttribute('data-map-src');
            if (!container || !src) return;
            const imgCount = Number(container.getAttribute('data-img-count') || 0);
            const switchBtn = imgCount > 0
                ? `<button type="button" class="media-mini-btn media-switch-corner" onclick="loadImages(this)"><i class="fas fa-images"></i> Images (${imgCount})</button>`
                : `<button type="button" class="media-mini-btn media-switch-corner" onclick="renderMediaActions(this.closest('.map-container'))"><i class="fas fa-times"></i></button>`;

            container.innerHTML = `${switchBtn}`;
            const iframe = document.createElement('iframe');
            iframe.src = src;
            iframe.loading = 'lazy';
            iframe.allowFullscreen = true;
            iframe.referrerPolicy = 'no-referrer-when-downgrade';
            container.appendChild(iframe);
        }

        function loadImages(button) {
            const container = button.closest('.map-container');
            if (!container) return;
            try {
                container._images = JSON.parse(container.getAttribute('data-images') || '[]');
            } catch (e) {
                container._images = [];
            }
            container._imgIndex = 0;
            renderGallery(container);
        }

        function renderGallery(container) {
            const images = container._images || [];
            const mapSrc = container.getAttribute('data-map-src') || '';
            const masjidName = container.getAttribute('data-masjid-name') || 'Mosquée';
            if (!images.length) {
                container.innerHTML = `<div class="gallery-empty">Aucune image disponible.</div>`;
                return;
            }

            const idx = ((container._imgIndex || 0) % images.length + images.length) % images.length;
            container._imgIndex = idx;
            const url = images[idx];

            container.innerHTML = `
                <div class="gallery-view">
                    <img src="${escapeHtml(url)}" alt="${escapeHtml(masjidName)}"
                         onclick="openLightbox('${escapeHtml(url)}', '${escapeHtml(masjidName)} (${idx + 1}/${images.length})')"
                         onerror="handleImgError(this)">
                    ${images.length > 1 ? `
                        <button type="button" class="gallery-nav gallery-prev" aria-label="Image précédente" onclick="stepGallery(this, -1)"><i class="fas fa-chevron-left"></i></button>
                        <button type="button" class="gallery-nav gallery-next" aria-label="Image suivante" onclick="stepGallery(this, 1)"><i class="fas fa-chevron-right"></i></button>
                    ` : ''}
                    <div class="gallery-bar">
                        <span>Photo ${idx + 1} / ${images.length}</span>
                        <div class="gallery-bar-actions">
                            <button type="button" class="media-mini-btn" onclick="openLightbox('${escapeHtml(url)}', '${escapeHtml(masjidName)} (${idx + 1}/${images.length})')"><i class="fas fa-expand"></i></button>
                            ${mapSrc ? `<button type="button" class="media-mini-btn" onclick="loadMap(this)"><i class="fas fa-map-marked-alt"></i> Carte</button>` : ''}
                            <button type="button" class="media-mini-btn" onclick="renderMediaActions(this.closest('.map-container'))"><i class="fas fa-times"></i></button>
                        </div>
                    </div>
                </div>`;
        }

        function handleImgError(imgEl) {
            const container = imgEl.closest('.map-container');
            if (!container) return;
            const images = container._images || [];
            const idx = container._imgIndex || 0;
            images.splice(idx, 1);

            if (images.length > 0) {
                container._imgIndex = idx >= images.length ? 0 : idx;
                renderGallery(container);
                return;
            }

            const mapSrc = container.getAttribute('data-map-src') || '';
            container.innerHTML = `
                <div class="gallery-empty">
                    <div><strong>Images non disponibles sur GitHub pour cette mosquée</strong></div>
                    <div style="display:flex; justify-content:center; gap:.4rem; margin-top:.55rem; flex-wrap:wrap;">
                        ${mapSrc ? `<button type="button" class="media-mini-btn" onclick="loadMap(this)"><i class="fas fa-map-marked-alt"></i> Afficher la carte</button>` : ''}
                        <button type="button" class="media-mini-btn" onclick="renderMediaActions(this.closest('.map-container'))">Fermer</button>
                    </div>
                </div>`;
        }

        function stepGallery(btn, delta) {
            const container = btn.closest('.map-container');
            if (!container) return;
            container._imgIndex = (container._imgIndex || 0) + delta;
            renderGallery(container);
        }

        const LIGHTBOX_PLACEHOLDER = 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7';

        function openLightbox(src, caption) {
            const lb = document.getElementById('imageLightbox');
            const img = document.getElementById('lightboxImg');
            img.src = src;
            img.alt = caption || 'Aperçu de la mosquée';
            document.getElementById('lightboxCaption').innerText = caption || '';
            lb.classList.add('open');
        }

        function closeLightbox() {
            const lb = document.getElementById('imageLightbox');
            const img = document.getElementById('lightboxImg');
            lb.classList.remove('open');
            img.src = LIGHTBOX_PLACEHOLDER;
        }

        document.addEventListener('keydown', e => {
            if (e.key === 'Escape') closeLightbox();
        });

        function filterMasjids() {
            const searchInput = document.getElementById('searchInput').value.toLowerCase();
            const regionFilter = document.getElementById('regionFilter').value;
            const cards = document.querySelectorAll('.masjid-card');
            let count = 0;
            cards.forEach(card => {
                const text = card.getAttribute('data-search') || '';
                const reg = card.getAttribute('data-region') || '';
                if (text.includes(searchInput) && (!regionFilter || reg === regionFilter)) {
                    card.style.display = 'flex';
                    count++;
                } else {
                    card.style.display = 'none';
                }
            });
            document.getElementById('resultsCount').innerText = `Affichage de ${count} mosquée${count > 1 ? 's' : ''}`;
            document.getElementById('emptyState').style.display = count === 0 ? 'block' : 'none';
        }
        filterMasjids();
    </script>
</body>
</html>"""

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(html_start + cards_html + html_end)

print(f"Website index.html updated successfully ({len(all_masjids)} masjids).")
