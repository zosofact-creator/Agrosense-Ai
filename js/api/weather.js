/**
 * AgroSense AI — weather, soil and evapotranspiration
 *
 * Open-Meteo, https://open-meteo.com — free, no API key, no attribution requirement
 * beyond good manners. Three things matter agronomically and are all real here:
 *   - soil_moisture_* : volumetric water content by depth (m³/m³)
 *   - soil_temperature_* : germination and root-activity driver
 *   - et0_fao_evapotranspiration : reference crop water demand (mm/day)
 * Together these replace the Math.random() "IoT sensors" of the prototype.
 */

import { getJson, query } from './net.js';

const FORECAST_URL = 'https://api.open-meteo.com/v1/forecast';
const CACHE_MS = 45 * 60 * 1000; // Open-Meteo updates hourly; 45 min is polite and fresh enough

const CURRENT = [
  'temperature_2m', 'relative_humidity_2m', 'apparent_temperature', 'is_day',
  'precipitation', 'rain', 'weather_code', 'cloud_cover',
  'wind_speed_10m', 'wind_gusts_10m', 'wind_direction_10m', 'surface_pressure',
];

const HOURLY = [
  'temperature_2m', 'relative_humidity_2m', 'precipitation_probability', 'precipitation',
  'weather_code', 'wind_speed_10m', 'wind_gusts_10m',
  'soil_temperature_0cm', 'soil_temperature_6cm', 'soil_temperature_18cm',
  'soil_moisture_0_1cm', 'soil_moisture_1_3cm', 'soil_moisture_3_9cm',
  'soil_moisture_9_27cm', 'soil_moisture_27_81cm',
  'et0_fao_evapotranspiration', 'dew_point_2m',
];

const DAILY = [
  'weather_code', 'temperature_2m_max', 'temperature_2m_min',
  'precipitation_sum', 'rain_sum', 'precipitation_probability_max', 'precipitation_hours',
  'wind_speed_10m_max', 'wind_gusts_10m_max',
  'et0_fao_evapotranspiration', 'sunrise', 'sunset', 'uv_index_max',
];

/** WMO weather codes → emoji + i18n-free English label + a Hindi label. */
export const WEATHER_CODES = {
  0: { icon: '☀️', en: 'Clear sky', hi: 'साफ़ आसमान' },
  1: { icon: '🌤️', en: 'Mainly clear', hi: 'मुख्यतः साफ़' },
  2: { icon: '⛅', en: 'Partly cloudy', hi: 'कुछ बादल' },
  3: { icon: '☁️', en: 'Overcast', hi: 'बादल छाए' },
  45: { icon: '🌫️', en: 'Fog', hi: 'कोहरा' },
  48: { icon: '🌫️', en: 'Freezing fog', hi: 'जमा देने वाला कोहरा' },
  51: { icon: '🌦️', en: 'Light drizzle', hi: 'हल्की फुहार' },
  53: { icon: '🌦️', en: 'Drizzle', hi: 'फुहार' },
  55: { icon: '🌦️', en: 'Heavy drizzle', hi: 'तेज़ फुहार' },
  56: { icon: '🌧️', en: 'Freezing drizzle', hi: 'ठंडी फुहार' },
  57: { icon: '🌧️', en: 'Freezing drizzle', hi: 'ठंडी फुहार' },
  61: { icon: '🌧️', en: 'Light rain', hi: 'हल्की बारिश' },
  63: { icon: '🌧️', en: 'Rain', hi: 'बारिश' },
  65: { icon: '🌧️', en: 'Heavy rain', hi: 'तेज़ बारिश' },
  66: { icon: '🌧️', en: 'Freezing rain', hi: 'ठंडी बारिश' },
  67: { icon: '🌧️', en: 'Freezing rain', hi: 'ठंडी बारिश' },
  71: { icon: '🌨️', en: 'Light snow', hi: 'हल्की बर्फ़' },
  73: { icon: '🌨️', en: 'Snow', hi: 'बर्फ़' },
  75: { icon: '❄️', en: 'Heavy snow', hi: 'भारी बर्फ़' },
  77: { icon: '❄️', en: 'Snow grains', hi: 'बर्फ़ के दाने' },
  80: { icon: '🌦️', en: 'Rain showers', hi: 'बारिश की बौछार' },
  81: { icon: '🌧️', en: 'Rain showers', hi: 'बारिश की बौछार' },
  82: { icon: '⛈️', en: 'Violent showers', hi: 'तेज़ बौछार' },
  85: { icon: '🌨️', en: 'Snow showers', hi: 'बर्फ़ की बौछार' },
  86: { icon: '🌨️', en: 'Snow showers', hi: 'बर्फ़ की बौछार' },
  95: { icon: '⛈️', en: 'Thunderstorm', hi: 'गरज के साथ तूफ़ान' },
  96: { icon: '⛈️', en: 'Thunderstorm with hail', hi: 'ओले के साथ तूफ़ान' },
  99: { icon: '⛈️', en: 'Severe hailstorm', hi: 'भारी ओलावृष्टि' },
};

export function describeCode(code) {
  return WEATHER_CODES[code] || { icon: '🌤️', en: 'Unsettled', hi: 'बदलता मौसम' };
}

/**
 * Fetch everything the app needs in one request.
 * Returns { current, hourly, daily, soil, meta } or null when there is no
 * network and nothing cached.
 */
export async function getWeather(lat, lon, { force = false } = {}) {
  if (typeof lat !== 'number' || typeof lon !== 'number') return null;

  // 3-decimal rounding (~110 m) keeps the cache key stable across GPS jitter.
  const key = `weather:${lat.toFixed(3)},${lon.toFixed(3)}`;
  const url = `${FORECAST_URL}?${query({
    latitude: lat.toFixed(4),
    longitude: lon.toFixed(4),
    current: CURRENT,
    hourly: HOURLY,
    daily: DAILY,
    timezone: 'auto',
    forecast_days: 7,
    past_days: 7, // needed for the 7-day water balance
  })}`;

  const res = await getJson(url, { cacheKey: key, maxAge: force ? 0 : CACHE_MS });
  if (!res.data) return null;

  return shape(res.data, { fromCache: res.fromCache, stale: res.stale, savedAt: res.savedAt });
}

/** Normalise the Open-Meteo payload into something the UI can use directly. */
function shape(raw, meta) {
  const c = raw.current || {};
  const hourly = raw.hourly || {};
  const daily = raw.daily || {};
  const nowIndex = nearestHourIndex(hourly.time);

  const current = {
    time: c.time,
    temp: round(c.temperature_2m, 1),
    feelsLike: round(c.apparent_temperature, 1),
    humidity: round(c.relative_humidity_2m, 0),
    precipitation: round(c.precipitation, 1),
    rain: round(c.rain, 1),
    code: c.weather_code ?? 0,
    cloudCover: round(c.cloud_cover, 0),
    windSpeed: round(c.wind_speed_10m, 1),
    windGusts: round(c.wind_gusts_10m, 1),
    windDirection: round(c.wind_direction_10m, 0),
    pressure: round(c.surface_pressure, 0),
    isDay: c.is_day === 1,
    ...describeCode(c.weather_code ?? 0),
  };

  // Soil values are volumetric water content (m³/m³). 0.35 in a loam is comfortable;
  // below ~0.15 the crop is stressed. The UI shows both the raw figure and a band.
  const soil = {
    index: nowIndex,
    moisture: {
      surface: pick(hourly.soil_moisture_0_1cm, nowIndex),
      shallow: pick(hourly.soil_moisture_1_3cm, nowIndex),
      mid: pick(hourly.soil_moisture_3_9cm, nowIndex),
      root: pick(hourly.soil_moisture_9_27cm, nowIndex),
      deep: pick(hourly.soil_moisture_27_81cm, nowIndex),
    },
    temperature: {
      surface: pick(hourly.soil_temperature_0cm, nowIndex),
      shallow: pick(hourly.soil_temperature_6cm, nowIndex),
      root: pick(hourly.soil_temperature_18cm, nowIndex),
    },
    et0: pick(hourly.et0_fao_evapotranspiration, nowIndex),
    dewPoint: pick(hourly.dew_point_2m, nowIndex),
  };

  return {
    latitude: raw.latitude,
    longitude: raw.longitude,
    elevation: raw.elevation,
    timezone: raw.timezone,
    current,
    soil,
    hourly,
    daily,
    meta,
  };
}

function round(value, decimals) {
  if (value === null || value === undefined) return null;
  const f = 10 ** decimals;
  return Math.round(Number(value) * f) / f;
}

function pick(series, index) {
  if (!Array.isArray(series) || index < 0) return null;
  return series[index] ?? null;
}

/** Index into the hourly arrays for the hour we are in right now. */
export function nearestHourIndex(times) {
  if (!Array.isArray(times) || !times.length) return -1;
  const now = Date.now();
  let best = 0;
  let bestGap = Infinity;
  for (let i = 0; i < times.length; i++) {
    const gap = Math.abs(new Date(times[i]).getTime() - now);
    if (gap < bestGap) { bestGap = gap; best = i; }
  }
  return best;
}

/** The next `hours` entries of a named hourly series, starting from now. */
export function hourlyAhead(weather, name, hours = 24) {
  const series = weather?.hourly?.[name];
  const times = weather?.hourly?.time;
  if (!Array.isArray(series) || !Array.isArray(times)) return [];
  const start = nearestHourIndex(times);
  return series.slice(start, start + hours).map((value, i) => ({
    time: times[start + i],
    value,
  }));
}

/** Split `daily` into the 7 past days and the 7 forecast days. */
export function splitDaily(weather) {
  const times = weather?.daily?.time || [];
  const todayIso = new Date().toISOString().slice(0, 10);
  const todayIndex = Math.max(0, times.indexOf(todayIso));
  const at = (name, i) => weather?.daily?.[name]?.[i] ?? null;

  const row = (i) => ({
    date: times[i],
    code: at('weather_code', i),
    tempMax: at('temperature_2m_max', i),
    tempMin: at('temperature_2m_min', i),
    rain: at('precipitation_sum', i),
    rainChance: at('precipitation_probability_max', i),
    rainHours: at('precipitation_hours', i),
    windMax: at('wind_speed_10m_max', i),
    gustMax: at('wind_gusts_10m_max', i),
    et0: at('et0_fao_evapotranspiration', i),
    uv: at('uv_index_max', i),
    sunrise: at('sunrise', i),
    sunset: at('sunset', i),
    ...describeCode(at('weather_code', i)),
  });

  return {
    past: times.slice(0, todayIndex).map((_, i) => row(i)),
    today: times.length ? row(todayIndex) : null,
    forecast: times.slice(todayIndex, todayIndex + 7).map((_, i) => row(todayIndex + i)),
  };
}

/**
 * Consecutive hours in the last `hours` where humidity ≥ 90% — the standard proxy
 * for leaf wetness duration, which is what actually drives fungal infection.
 */
export function leafWetnessHours(weather, hours = 24) {
  const times = weather?.hourly?.time || [];
  const rh = weather?.hourly?.relative_humidity_2m || [];
  const rain = weather?.hourly?.precipitation || [];
  const end = nearestHourIndex(times);
  if (end < 0) return 0;
  const start = Math.max(0, end - hours);
  let wet = 0;
  for (let i = start; i <= end; i++) {
    if ((rh[i] ?? 0) >= 90 || (rain[i] ?? 0) > 0.1) wet++;
  }
  return wet;
}

/**
 * Water balance over a window: rainfall in, ET0 out.
 * Returns mm. Negative `balance` means the crop drew down stored soil water.
 */
export function waterBalance(weather, days = 7) {
  const times = weather?.daily?.time || [];
  const rain = weather?.daily?.precipitation_sum || [];
  const et0 = weather?.daily?.et0_fao_evapotranspiration || [];
  const todayIndex = Math.max(0, times.indexOf(new Date().toISOString().slice(0, 10)));
  const start = Math.max(0, todayIndex - days);

  let rainSum = 0;
  let et0Sum = 0;
  for (let i = start; i < todayIndex; i++) {
    rainSum += Number(rain[i]) || 0;
    et0Sum += Number(et0[i]) || 0;
  }
  return {
    days: todayIndex - start,
    rain: Math.round(rainSum * 10) / 10,
    demand: Math.round(et0Sum * 10) / 10,
    balance: Math.round((rainSum - et0Sum) * 10) / 10,
  };
}

/** Rain expected in the next `hours`, in mm, plus the peak hourly probability. */
export function rainAhead(weather, hours = 24) {
  const amounts = hourlyAhead(weather, 'precipitation', hours);
  const chances = hourlyAhead(weather, 'precipitation_probability', hours);
  return {
    mm: Math.round(amounts.reduce((sum, h) => sum + (Number(h.value) || 0), 0) * 10) / 10,
    chance: chances.reduce((max, h) => Math.max(max, Number(h.value) || 0), 0),
  };
}
