/**
 * Pexels API Service
 * ==================
 * API key is read automatically from frontend/.env
 * Set: REACT_APP_PEXELS_KEY=your_key_here
 *
 * Pexels = Stock Photo SEARCH (not image generation)
 * Free: 200 requests/hour, 20,000/month
 * Get key: https://www.pexels.com/api/
 */

// ── Reads key from frontend/.env automatically ──
const PEXELS_API_KEY = process.env.REACT_APP_PEXELS_KEY || '';
const PEXELS_BASE    = 'https://api.pexels.com/v1';

// In-memory cache to avoid duplicate requests
const cache = {};

export const hasPexelsKey = () => Boolean(PEXELS_API_KEY && PEXELS_API_KEY !== 'your_key_here');

/**
 * Search Pexels for a single fashion photo.
 * Returns photo object or null on failure / no key.
 */
export async function searchPexelsPhoto(query, orientation = 'portrait') {
  if (!hasPexelsKey()) return null;

  const cacheKey = `${query}__${orientation}`;
  if (cache[cacheKey]) return cache[cacheKey];

  try {
    const res = await fetch(
      `${PEXELS_BASE}/search?query=${encodeURIComponent(query)}&per_page=3&orientation=${orientation}&size=medium`,
      { headers: { Authorization: PEXELS_API_KEY } }
    );
    if (!res.ok) return null;

    const data = await res.json();
    if (!data.photos?.length) return null;

    // Pick randomly from top 3 for variety
    const photo = data.photos[Math.floor(Math.random() * data.photos.length)];
    const result = {
      url:            photo.src.medium,
      urlSmall:       photo.src.small,
      urlLarge:       photo.src.large,
      photographer:   photo.photographer,
      photographerUrl:photo.photographer_url,
      pexelsPage:     photo.url,
      avgColor:       photo.avg_color,
      alt:            photo.alt || query,
    };

    cache[cacheKey] = result;
    return result;
  } catch {
    return null;
  }
}

/**
 * Build outfit search query from recommendation text.
 */
export function buildOutfitQuery(topItem = '', gender, occasion) {
  const gWord  = gender === 'female' ? 'women' : 'men';
  const occMap = {
    casual:   'casual street style',
    formal:   'formal business attire',
    wedding:  'wedding fashion',
    party:    'party night out fashion',
    business: 'business professional attire',
    date:     'date night fashion',
  };
  const occ  = occMap[occasion] || 'fashion';
  // Strip embroidery/detail words that confuse search
  const clean = topItem
    .replace(/\b(embroidery|thread|zari|border|detail|work|accented|embellished|with)\b/gi, '')
    .replace(/\s+/g, ' ').trim();

  return `${gWord} ${clean} ${occ} outfit`.slice(0, 80);
}

/**
 * Build query for Indian outfit photos.
 */
export function buildIndianQuery(outfitText = '', gender) {
  const gWord   = gender === 'female' ? 'women' : 'men';
  const garment = outfitText.match(/saree|lehenga|anarkali|sherwani|kurta|bandhgala|pathani/i)?.[0] || 'Indian ethnic';
  return `${gWord} Indian ${garment} traditional fashion`;
}

/**
 * Build query for colour reference images.
 */
export function buildColorQuery(colorName = '', undertone = '') {
  const toneMap = {
    warm:    'warm earth tones fashion',
    cool:    'cool tones fashion',
    neutral: 'neutral tones fashion',
  };
  return `${colorName} ${toneMap[undertone] || 'fashion outfit'} style`.slice(0, 60);
}
