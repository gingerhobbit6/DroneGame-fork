"""Six explicitly selected crewed aircraft visual studies, not gameplay additions."""

from drone_catalogue_asia import entry

CREWED_ASSETS = {
    'dauphin': entry('AS365N3 Dauphin', 'dauphin_airframe:build_dauphin',
        {'main_rotor':'Y','tail_rotor':'X'},
        'Blue and white AS365N3, gear down, four main blades and ten-blade Fenestron; no asserted current unit fit.',
        ['https://www.dcrh.co.uk/galleries-about-david/military-on-salisbury-plain/2020-military-on-salisbury-plain/',
         'https://aviapages.com/media/2022/03/22/TD_AS365_N3.pdf',
         'https://www.easa.europa.eu/sites/default/files/dfu/EASA-OEB-Final-Report-Eurocopter_AS365_EC_155%20B--B1-02-08022012.pdf']),
    'chinook': entry('RAF Chinook', 'chinook_airframe:build_chinook',
        {'rotor_front':'Y','rotor_rear':'Y'},
        'Green RAF Chinook interpretation with conventional side tanks, closed ramp and no refuelling probe; mixed small fittings are approximate.',
        ['https://www.raf.mod.uk/aircraft/current-aircraft/chinook1/',
         'https://www.gov.uk/government/news/chinook-crew-hit-by-bullets-are-commended',
         'https://www.boeing.com/defense/military-rotorcraft/h-47-chinook']),
    'merlin': entry('Royal Navy Merlin Mk2', 'merlin_airframe:build_merlin',
        {'main_rotor':'Y','tail_rotor':'X'},
        'Maritime Mk2 interpretation, unfolded five-blade main rotor and four-blade tail rotor, gear down; no Crowsnest bag or external stores.',
        ['https://www.royalnavy.mod.uk/equipment/aircraft/merlin',
         'https://www.gov.uk/government/news/royal-navys-next-generation-helicopters-ready-for-action',
         'https://assets.publishing.service.gov.uk/media/5a75b5a1e5274a43682995ef/Merlin_Infographic.pdf',
         'https://www.airpower.gv.at/westland-aw101-merlin-mk-2/?lang=en']),
    'a400m': entry('RAF A400M Atlas', 'a400m_airframe:build_a400m',
        {f'propeller_{side}{n}':'Z' for side in ('l','r') for n in (1,2)},
        'Grey Atlas flight exterior, gear and ramp closed, four eight-bladed propellers. Public length and span, approximate surface detail.',
        ['https://www.raf.mod.uk/aircraft/current-aircraft/atlas-c1-a400m/',
         'https://www.gov.uk/government/news/first-uk-a400m-atlas-delivered-to-the-raf',
         'https://www.easa.europa.eu/en/downloads/7276/en']),
    'typhoon': entry('RAF Typhoon FGR4', 'typhoon_airframe:build_typhoon', {},
        'Clean gear-up single-seat Typhoon exterior with delta wing, canards, twin exhausts and wingtip defensive-aids pods; no external stores.',
        ['https://www.raf.mod.uk/aircraft/current-aircraft/typhoon-fgr41/',
         'https://www.des.mod.uk/our-projects/raf-procurement-support/typhoon/',
         'https://www.eurofighter.com/the-aircraft']),
    'boeing747': entry('Boeing 747-8 Intercontinental', 'boeing747_airframe:build_boeing747', {},
        'Gear-up passenger 747-8 with extended upper deck, raked wing tips and generic white/blue livery. No airline branding.',
        ['https://www.boeing.com/commercial/747-8',
         'https://www.lufthansagroup.com/en/company/fleet/lufthansa-and-regional-partners/boeing-747-8.html']),
}
for spec in CREWED_ASSETS.values():
    spec['render_directory'] = 'aircraft'
    spec['grounded'] = False
