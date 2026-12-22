import { describe, expect, it } from 'vitest';
import { applyLocation, countryFromTrace, fromIp, nearestPlace, PLACES, placeOf, regionOfCountry } from '../src/club/location';
import { ROSTER } from '../src/club/roster';
import locationSrc from '../src/club/location.ts?raw';

describe('player location', () => {
  it('knows the country of every club member’s city', () => {
    for (const m of ROSTER) expect(placeOf(m.city), m.city).toBeTruthy();
  });
  it('agrees with the roster on each member’s region', () => {
    for (const m of ROSTER) expect(regionOfCountry(placeOf(m.city)!.country), m.city).toBe(m.region);
  });
  it('finds the nearest listed city', () => {
    expect(nearestPlace(25.08, 55.14).city).toBe('Dubai'); // Dubai Marina
    expect(nearestPlace(22.28, 114.16).city).toBe('Hong Kong');
    expect(nearestPlace(51.45, -0.3).city).toBe('London');
  });
  it('fills city, country and region together', () => {
    const p = { region: 'Europe' } as { region: string; city?: string; country?: string; locSource?: string };
    applyLocation(p as never, { city: 'Mumbai', country: 'IN', source: 'manual' });
    expect(p).toMatchObject({ city: 'Mumbai', country: 'IN', region: 'South Asia', locSource: 'manual' });
  });
  it('lists each city once', () => {
    const seen = new Set(PLACES.map((p) => p[0]));
    expect(seen.size).toBe(PLACES.length);
  });
  it('reads the country from the host’s own trace, and nothing else', () => {
    expect(countryFromTrace('fl=1\nh=jongclub.chacklate.com\nip=203.0.113.9\nloc=IN\ntls=TLSv1.3\n')).toBe('IN');
    expect(countryFromTrace('loc=XX\n')).toBeNull();
    expect(countryFromTrace('loc=T1\n')).toBeNull();
    expect(countryFromTrace('h=example\n')).toBeNull();
  });
  it('asks no lookup service off the game’s own addresses', async () => {
    expect(await fromIp()).toBeNull();
  });
  it('sends nobody’s address to a third-party lookup service', () => {
    expect(locationSrc).not.toMatch(/ipapi\.co|ipwho\.is|ipinfo|geoip|ip-api/i);
  });
});
