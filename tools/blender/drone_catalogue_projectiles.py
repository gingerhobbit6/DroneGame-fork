"""Missile and interceptor exteriors; separate IDs from their launcher artwork."""
from drone_catalogue_asia import entry

QUAD_AXIAL={f'rotor_{i}':'Z' for i in range(1,5)}
PROJECTILE_ASSETS={
    'camm':entry('MBDA CAMM','missile_airframes:build_camm',{},
        'Standard 3.2 m by 166 mm CAMM, deployed tail fins. Fin span and surface detail estimated from MBDA photographs; not CAMM-ER.',
        ['https://www.mbda-systems.com/products/force-protection/camm-family/camm',
         'https://www.mbda-systems.com/sites/mbda/files/2024-06/2023%20CAMM%20datasheet.pdf']),
    'amraam':entry('AIM-120C AMRAAM for NASAMS','missile_airframes:build_amraam',{},
        '3.66 m by 177.8 mm AIM-120 family with clipped C-style fins, approximately 0.427 m diagonal fin envelope. Generic live-round colours; not AMRAAM-ER.',
        ['https://www.af.mil/About-Us/Fact-Sheets/Display/Article/104576/aim-120-amraam/',
         'https://www.af.mil/News/Art/igphoto/2000424178/',
         'https://www.ydn.com.tw/tw/News/ugC_News_Detail.aspx?ID=633006',
         'https://www.kongsberg.com/what-we-do/defence-and-security/integrated-air-and-missile-defence/nasams-air-defence-system/']),
    'starstreak':entry('Thales Starstreak exterior','missile_airframes:build_starstreak',{},
        'Approximate 1.4 m full-round exterior with three visible closed dart shapes and carrier. Internal exhibit detail omitted; no separation animation or terminal dart model.',
        ['https://www.gichd.org/fileadmin/uploads/gichd/Publications/GICHD_Explosive_Ordnance_Guide_for_Ukraine_2022_v18.pdf',
         'https://www.army.mod.uk/learn-and-explore/equipment/artillery-and-air-defence/starstreak-high-velocity-missile/']),
    'lmm':entry('Thales LMM Martlet','missile_airframes:build_lmm',{},
        'Approximate 1.3 m by 76 mm LMM exterior with forward and aft fins. Public manufacturer dimensions and MOD illustration; no internal components.',
        ['https://www.globalsecurity.org/military/library/news/2011/04/mil-110413-thales01.htm',
         'https://assets.publishing.service.gov.uk/media/67efe5b1cb0feef57df7e578/March_April_2025_Desider.pdf']),
    'coyote2':entry('RTX Coyote Block 2','missile_airframes:build_coyote2',{},
        'Original turbine-powered Block 2 exterior interpretation. Blunt pale radome and cruciform fins from RTX exhibit photographs. 1.2 m length and all dimensions are art estimates, not verified specifications.',
        ['https://www.rtx.com/raytheon/what-we-do/integrated-air-and-missile-defense/coyote']),
    'frankenburg_mk1':entry('Frankenburg Mark I','missile_airframes:build_frankenburg',{},
        'Manufacturer 0.65 m length; diameter, fin span and surface detail estimated from current Mark I product illustration. No engineering internals.',
        ['https://frankenburg.tech/missile-systems/','https://frankenburg.tech/media-assets/']),
    'sting':entry('Wild Hornets STING','interceptor_airframes:build_sting',QUAD_AXIAL,
        'Axial quad-rotor interpretation of the manufacturer photograph with short stabilisers and nose sleeve. Approximately 0.6 m body; all physical dimensions are unverified art estimates.',
        ['https://wildhornets.com/en/sting-interceptor']),
    'p1sun':entry('SkyFall P1-SUN','interceptor_airframes:build_p1sun',QUAD_AXIAL,
        'BEDEX 2026 cylindrical four-propeller exhibit appearance with nose visor and aft fins. Approximately 0.75 m body; dimensions unverified. Not the later JetKiller.',
        ['https://www.armyrecognition.com/archives/archives-defense-exhibitions/2026-archives-news-defense-exhibitions/bedex-2026/ukraines-skyfall-positions-p1-sun-drone-interceptor-as-scalable-new-option-for-european-air-defense']),
    'dronehunter':entry('Fortem DroneHunter F700','interceptor_airframes:build_dronehunter',
        {f'rotor_{i}':'Y' for i in range(1,7)},
        'Six rotors, cream shell, landing legs and closed net cartridges. Based on the 2023 F700 brief with 1.98 m tip-to-tip width, 1.63 m length and 0.69 m height. No fired net animation.',
        ['https://fortemtech.com/assets/pdf/solution-brief-man-portable.pdf',
         'https://fortemtech.com/products/dronehunter-f700/']),
    'merops':entry('MEROPS AS3 Surveyor','interceptor_airframes:build_merops',{'propeller':'Z'},
        'Grey US Army photographed Surveyor appearance, straight wing, vertical tip plates, canted tail and pusher propeller. Approximately 0.95 m body and 1.24 m span are unverified art estimates.',
        ['https://pit.army.mil/success/gtead-delivers-rapid-counterdrone-capability-natos-eastern-flank/',
         'https://www.perennialautonomy.com/']),
}
for key,spec in PROJECTILE_ASSETS.items():
    spec['render_directory']='projectiles'
    spec['grounded']=False
    spec['category']='projectile' if key in ('camm','amraam','starstreak','lmm','coyote2','frankenburg_mk1') else 'aircraft'
