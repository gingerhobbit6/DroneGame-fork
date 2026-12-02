// Public speed references checked 16 November 2026. These are game reference
// speeds, not measured acceleration curves or guaranteed speeds at every range.
// Mach depends on air temperature. 340.3 m/s is a fixed 15 C sea-level reference;
// changing weather does not currently change the game's projectile speed.
export const MACH_REFERENCE_MPS = 340.3;
export const kmhToMps = (kmh) => kmh / 3.6;
export const mphToMps = (mph) => mph * 0.44704;
const source = (label, url) => ({ label, url });

export const PROJECTILE_SPEEDS = {
  missile_skysabre: {
    mps: mphToMps(2300), quality: 'published-maximum',
    basis: 'Speed reference: about 1,028 m/s, converted from the British Army and MBDA figure of 2,300 mph for CAMM. This rounded public figure is not a flight-average speed.',
    sources: [source('British Army: Sky Sabre speed', 'https://www.army.mod.uk/learn-and-explore/equipment/artillery-and-air-defence/sky-sabre/')],
  },
  missile_l: {
    mps: 4 * MACH_REFERENCE_MPS, quality: 'family-reference',
    basis: 'Speed reference: about 1,361 m/s, using the USAF Museum AIM-120 family figure of Mach 4 and 340.3 m/s per Mach. That air-launched figure is an approximation for this NASAMS entry, not a verified ground-launch maximum or average.',
    sources: [source('USAF Museum: AIM-120 speed', 'https://www.nationalmuseum.af.mil/Visit/Museum-Exhibits/Fact-Sheets/Display/Article/196742/hughes-aim-120-amraam/')],
  },
  missile_hvm: {
    mps: 4 * MACH_REFERENCE_MPS, quality: 'published-lower-bound',
    basis: 'Speed reference: about 1,361 m/s, the Mach 4 boundary of the British Army report on Stormer crews at Ramstein Legacy. Uses 340.3 m/s per Mach. The general Army equipment page only says greater than Mach 3; neither gives a full speed profile or precise maximum. The game still represents three contact darts as one probabilistic round with an abstract hit envelope.',
    sources: [source('British Army: Stormer exercise, greater than Mach 4', 'https://www.army.mod.uk/news/poland-exercise-shows-nato-s-commitment-to-readiness/'),
      source('British Army: Starstreak general specification', 'https://www.army.mod.uk/learn-and-explore/equipment/artillery-and-air-defence/starstreak-high-velocity-missile/')],
  },
  missile_rr: {
    mps: 1.5 * MACH_REFERENCE_MPS, quality: 'published-approximation',
    basis: 'Speed reference: about 510 m/s, from the original Thales LMM announcement of approximately Mach 1.5, using 340.3 m/s per Mach. Later greater-than claims do not provide a precise maximum.',
    sources: [source('Thales LMM announcement, archived by GlobalSecurity', 'https://www.globalsecurity.org/military/library/news/2011/04/mil-110413-thales01.htm')],
  },
  missile_s: {
    mps: kmhToMps(1000), quality: 'published-lower-bound',
    basis: 'Speed reference: about 278 m/s, the conservative boundary of Frankenburg\'s December 2025 claim exceeding 1,000 km/h. The current Mark I product page says high subsonic, so this is not a precise published maximum.',
    sources: [source('Frankenburg: Mark I live demonstration', 'https://frankenburg.tech/frankenburg-technologies-demonstrates-first-full-kill-chain-intercept-with-mark-i-missile/')],
  },
  missile: {
    mps: 150, quality: 'assumption',
    basis: 'Speed reference: 150 m/s remains an ASSUMPTION. RTX confirms the turbine-powered Coyote Block 2 but publishes no numeric speed on the page reviewed. The newer rocket-powered Block 2C+RM is a different version.',
    sources: [source('RTX: Coyote versions', 'https://www.rtx.com/raytheon/what-we-do/integrated-air-and-missile-defense/coyote')],
  },
  interceptor: {
    mps: kmhToMps(280), quality: 'published-maximum',
    basis: 'Speed reference: about 77.8 m/s, converted from Wild Hornets\' published 280 km/h maximum. Its separately published cruise speed is 140-170 km/h. The game uses the maximum reference for an interception, not the cruise figure.',
    sources: [source('Wild Hornets: STING specifications', 'https://wildhornets.com/en/sting-interceptor')],
  },
  interceptor_p1: {
    mps: kmhToMps(310), quality: 'exhibit-claim',
    basis: 'Speed reference: about 86.1 m/s, from the up to 310 km/h maximum on the SkyFall P1-SUN exhibit placard photographed at BEDEX 2026. A Suspilne operator interview gives 300 km/h. Version and payload can change this; higher JetKiller claims are not applied.',
    sources: [source('SkyFall exhibit placard, photographed by Army Recognition at BEDEX 2026', 'https://www.armyrecognition.com/archives/archives-defense-exhibitions/2026-archives-news-defense-exhibitions/bedex-2026/ukraines-skyfall-positions-p1-sun-drone-interceptor-as-scalable-new-option-for-european-air-defense'),
      source('Suspilne: operator interview, P1-SUN speed', 'https://suspilne.media/amp/chernihiv/1411232-zbili-2-reaktivnih-bpla-za-4-hvilini-ak-pracue-ekipaz-perehopluvaciv-selbi-na-cernigivsini/')],
  },
  interceptor_s: {
    mps: 25, quality: 'published-maximum',
    basis: 'Speed reference: 25 m/s, explicitly published by Fortem for F700 attack and pursue modes in its 2023 man-portable solution brief. Net capture is still simplified to the existing game damage rule.',
    sources: [source('Fortem: F700 speed, page 2', 'https://fortemtech.com/assets/pdf/solution-brief-man-portable.pdf')],
  },
  interceptor_l: {
    mps: 78, quality: 'assumption',
    basis: 'Speed reference: 78 m/s remains an ASSUMPTION based on earlier reporting. The US Army confirms MEROPS and its maker Perennial Autonomy (formerly Project Eagle), but the primary pages reviewed provide no numeric speed.',
    sources: [source('US Army: MEROPS and manufacturer', 'https://pit.army.mil/success/gtead-delivers-rapid-counterdrone-capability-natos-eastern-flank/')],
  },
};

export const projectileSpeed = (id) => PROJECTILE_SPEEDS[id].mps;

export function addSpeedEvidence(id, def) {
  const evidence = PROJECTILE_SPEEDS[id];
  if (!evidence) return;
  def.ref.basis += ` ${evidence.basis} Flight acceleration and turns remain game approximations; speed can be edited in Figures.`;
  def.ref.sources.push(...evidence.sources);
}
