// GET /api/geo -> { country: "US", region: "GA" }
// Hallway Dash's first guess for the State / Country leaderboards. Cloudflare already knows the visitor's country and
// region (state / province) from the IP address at its edge; this returns ONLY those two codes. Nothing is stored or
// logged, no city, postcode or coordinates are ever sent, and the game lets the player change the guess (under-13
// players never call this). CORS is open so the Android app (file://) can ask too.
export async function onRequest({ request }) {
  const cf = request.cf || {};
  const country = /^[A-Z]{2}$/.test(cf.country || '') && cf.country !== 'T1' && cf.country !== 'XX' ? cf.country : '';
  const region = country && /^[A-Z0-9]{1,3}$/.test(cf.regionCode || '') ? cf.regionCode : '';
  return new Response(JSON.stringify({ country, region }), {
    headers: { 'Content-Type': 'application/json', 'Cache-Control': 'private, no-store', 'Access-Control-Allow-Origin': '*', 'X-Robots-Tag': 'noindex' }
  });
}
