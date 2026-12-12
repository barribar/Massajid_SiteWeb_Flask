import os
import sqlite3
from urllib.parse import quote
from flask import Flask, render_template, request, jsonify, send_from_directory, abort

app = Flask(__name__)

IMAGE_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.webp', '.gif')
GITHUB_RAW_BASE = "https://raw.githubusercontent.com/barribar/massajid_images/main/images"


def get_db_connection():
    conn = sqlite3.connect('massajid.db')
    conn.row_factory = sqlite3.Row
    return conn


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


def resolve_image_file(rel_path):
    """Cherche un chemin relatif d'image dans ./images ou à la racine du projet."""
    norm = rel_path.replace('\\', '/').lstrip('/')
    base_dir = os.path.abspath(os.getcwd())
    candidates = [
        os.path.join(base_dir, 'images', norm),
        os.path.join(base_dir, norm),
    ]
    if norm.startswith('Massajid/'):
        candidates.append(os.path.join(base_dir, 'images', norm[len('Massajid/'):]))

    for candidate in candidates:
        real_candidate = os.path.abspath(candidate)
        if not real_candidate.startswith(base_dir):
            continue
        if os.path.isfile(real_candidate):
            return real_candidate
    return None


@app.route('/')
def index():
    """Page d'accueil avec liste des régions."""
    conn = get_db_connection()
    regions = conn.execute("SELECT * FROM massajid_app_regions").fetchall()
    conn.close()
    return render_template('index.html', regions=regions)


@app.route('/api/regions')
def api_regions():
    conn = get_db_connection()
    regions = [dict(r) for r in conn.execute("SELECT * FROM massajid_app_regions").fetchall()]
    conn.close()
    return jsonify({'regions': regions})


@app.route('/api/masjids')
def api_masjids():
    """API pour récupérer les mosquées avec la jointure complète et le nombre d'images."""
    region_id = request.args.get('region_id', type=int)

    conn = get_db_connection()
    query = """
        SELECT m.*,
               p.nomFr as province_nomFr,
               pr.nomFr as prefecture_nomFr,
               r.nomFr as region_nomFr,
               COUNT(CASE WHEN i.njpg IS NOT NULL AND LOWER(i.njpg) NOT LIKE '%.txt' THEN 1 END) as image_count
        FROM massajid_app_masjid m
        JOIN massajid_app_prefectures pr ON m.prefecture_id = pr.id
        JOIN massajid_app_provinces p ON pr.province_id = p.id
        JOIN massajid_app_regions r ON p.region_id = r.id
        LEFT JOIN massajid_app_images i ON i.masjid_id = m.id
    """
    params = []
    if region_id:
        query += " WHERE p.region_id = ?"
        params.append(region_id)

    query += " GROUP BY m.id"

    results = [dict(m) for m in conn.execute(query, params).fetchall()]
    conn.close()

    return jsonify({'masjids': results, 'count': len(results)})


@app.route('/api/masjids/<int:masjid_id>/images')
def api_masjid_images(masjid_id):
    """Retourne les URLs des images d'une mosquée (local si présent, sinon GitHub raw)."""
    conn = get_db_connection()
    masjid = conn.execute(
        "SELECT id, nomFr, image_dir FROM massajid_app_masjid WHERE id = ?",
        (masjid_id,)
    ).fetchone()
    if not masjid:
        conn.close()
        return jsonify({'error': 'Mosquée introuvable', 'images': []}), 404

    rows = conn.execute(
        "SELECT njpg FROM massajid_app_images WHERE masjid_id = ? ORDER BY id",
        (masjid_id,)
    ).fetchall()
    conn.close()

    rel_dir = normalize_image_dir(masjid['image_dir'])
    images = []
    seen_urls = set()

    for row in rows:
        name = (row['njpg'] or '').strip()
        if not name or name.lower().endswith('.txt'):
            continue

        has_ext = name.lower().endswith(IMAGE_EXTENSIONS)
        candidate_names = [name] if has_ext else [f"{name}{ext}" for ext in IMAGE_EXTENSIONS]

        url = None
        source = 'github'
        for cname in candidate_names:
            rel_path = f"{rel_dir}/{cname}" if rel_dir else cname
            if resolve_image_file(rel_path):
                url = f"/images/{quote(rel_path, safe='/')}"
                source = 'local'
                break

        if not url:
            url = build_github_image_url(masjid['image_dir'], name)

        if url not in seen_urls:
            seen_urls.add(url)
            images.append({
                'url': url,
                'name': name,
                'source': source,
            })

    fallback_url = build_github_image_url(masjid['image_dir'], '01')
    if fallback_url not in seen_urls:
        images.append({
            'url': fallback_url,
            'name': '01',
            'source': 'github-fallback',
        })

    return jsonify({
        'masjid_id': masjid_id,
        'nomFr': masjid['nomFr'],
        'images': images,
        'count': len(images),
    })


@app.route('/images/<path:filename>')
def serve_image(filename):
    resolved = resolve_image_file(filename)
    if not resolved:
        abort(404)
    directory = os.path.dirname(resolved)
    basename = os.path.basename(resolved)
    return send_from_directory(directory, basename)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
