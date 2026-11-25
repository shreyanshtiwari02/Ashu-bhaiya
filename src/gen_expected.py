"""Generates 09_expected.html: expected MCQs + one-liner revision (bilingual)."""
import html, pathlib

# (unit, question_en, question_hi, [options], correct_index, explanation_en, explanation_hi)
Q = [
 ("t2","If the radius of a planet is halved and its mass stays the same, its escape velocity becomes:",
  "यदि ग्रह की त्रिज्या आधी हो जाए और द्रव्यमान वही रहे, तो पलायन वेग:",
  ["Half","Same","√2 times","Four times"],2,"v ∝ √(1/R) → √2.","v ∝ √(1/R) → √2 गुना।"),
 ("t2","The blue colour of the sky is due to:","आकाश का नीला रंग किस कारण है?",
  ["Reflection","Rayleigh scattering","Total internal reflection","Diffraction"],1,"Shorter (blue) wavelengths scatter most.","छोटी (नीली) तरंगदैर्ध्य सर्वाधिक प्रकीर्णित।"),
 ("t2","'Pacing problem' in technology governance is another name for:","प्रौद्योगिकी शासन में 'पेसिंग प्रॉब्लम' किसका दूसरा नाम है?",
  ["Digital divide","Regulatory gap","Leapfrogging","Brain drain"],1,"Law moves slower than technology.","कानून तकनीक से धीमा चलता है।"),
 ("t2","A technology that can be used for both civilian and military purposes is called:","नागरिक और सैन्य दोनों उद्देश्यों में प्रयुक्त होने वाली तकनीक कहलाती है:",
  ["Disruptive","Dual-use","Frugal","Open-source"],1,"E.g., drones, AI, encryption.","जैसे ड्रोन, AI, एन्क्रिप्शन।"),
 ("t3","In an 8-bit two's complement system, the range of numbers is:","8-बिट टू'ज़ कॉम्प्लिमेंट में संख्याओं की सीमा:",
  ["0 to 255","−127 to +127","−128 to +127","−256 to +255"],2,"−2⁷ to 2⁷−1.","−2⁷ से 2⁷−1 तक।"),
 ("t3","Which normal form removes transitive dependency?","कौन-सा नॉर्मल फ़ॉर्म संक्रामी निर्भरता हटाता है?",
  ["1NF","2NF","3NF","4NF"],2,"3NF = 2NF + no transitive dependency.","3NF = 2NF + कोई संक्रामी निर्भरता नहीं।"),
 ("t3","Which malware spreads across networks by itself without attaching to a host file?","कौन-सा मैलवेयर बिना होस्ट फ़ाइल के नेटवर्क पर स्वयं फैलता है?",
  ["Virus","Worm","Trojan","Adware"],1,"Virus needs a host; worm self-replicates.","वायरस को होस्ट चाहिए; वर्म स्वयं फैलता है।"),
 ("t3","Cyber incidents must be reported to CERT-In within:","साइबर घटनाओं की सूचना CERT-In को कितने समय में देनी होती है?",
  ["1 hour","6 hours","24 hours","72 hours"],1,"CERT-In directions, 2022.","CERT-In निर्देश, 2022।"),
 ("t3","Section 66F of the IT Act, 2000 deals with:","IT अधिनियम 2000 की धारा 66F संबंधित है:",
  ["Identity theft","Cyber terrorism","Obscenity","Blocking of websites"],1,"Punishment up to life imprisonment.","आजीवन कारावास तक दंड।"),
 ("t3","National cyber-crime helpline number is:","राष्ट्रीय साइबर अपराध हेल्पलाइन नंबर:",
  ["112","1098","1930","181"],2,"Run by I4C, MHA.","I4C, गृह मंत्रालय द्वारा।"),
 ("t3","An AI agent that learns from rewards and penalties uses:","इनाम और दंड से सीखने वाला AI एजेंट किसका उपयोग करता है?",
  ["Supervised learning","Unsupervised learning","Reinforcement learning","Rule-based expert system"],2,"Trial-and-error with rewards.","इनाम-दंड से प्रयास-त्रुटि।"),
 ("t3","PEAS in AI agent design stands for:","AI एजेंट डिज़ाइन में PEAS का अर्थ:",
  ["Program, Environment, Agent, System","Performance, Environment, Actuators, Sensors","Perception, Execution, Action, Search","Planning, Evaluation, Analysis, Search"],1,"Framework to specify an agent's task.","एजेंट के कार्य को परिभाषित करने का ढाँचा।"),
 ("t3","Kruskal's and Prim's algorithms are used to find:","क्रुस्कल और प्रिम एल्गोरिदम किसके लिए हैं?",
  ["Shortest path","Minimum spanning tree","Maximum flow","Sorting"],1,"Connect all nodes at minimum total cost.","सभी नोड न्यूनतम लागत में जोड़ना।"),
 ("t3","In robotics, finding joint angles for a desired end-effector position is called:","वांछित एंड-इफ़ेक्टर स्थिति हेतु जोड़ों के कोण ज्ञात करना कहलाता है:",
  ["Forward kinematics","Inverse kinematics","Dynamics","SLAM"],1,"Position → joint angles.","स्थिति → कोण।"),
 ("t3","A robot is at a 'singularity' when the determinant of its Jacobian is:","जब जैकोबियन का सारणिक ___ हो तो रोबोट 'सिंगुलैरिटी' पर होता है:",
  ["1","Zero","Infinite","Negative"],1,"It loses a degree of freedom.","एक स्वतंत्रता कोटि खो देता है।"),
 ("t3","Which is a bottom-up method of making nanomaterials?","नैनो-पदार्थ बनाने की 'बॉटम-अप' विधि कौन-सी है?",
  ["Ball milling","Lithography","Chemical vapour deposition","Etching"],2,"Builds atom by atom.","परमाणु-दर-परमाणु निर्माण।"),
 ("t3","The Nobel Prize in Chemistry 2023 was awarded for:","रसायन नोबेल 2023 किसके लिए दिया गया?",
  ["CRISPR","Quantum dots","Graphene","Lithium-ion batteries"],1,"Bawendi, Brus, Ekimov.","बावेंडी, ब्रूस, एकिमोव।"),
 ("t3","DNA ligase is known as:","DNA लाइगेज़ को कहते हैं:",
  ["Molecular scissors","Molecular glue","Molecular taxi","Molecular marker"],1,"It joins DNA fragments.","यह DNA टुकड़ों को जोड़ता है।"),
 ("t3","Taq polymerase used in PCR is obtained from:","PCR में प्रयुक्त Taq पॉलीमरेज़ प्राप्त होता है:",
  ["E. coli","Thermus aquaticus","Agrobacterium","Bacillus thuringiensis"],1,"Heat-stable enzyme from a hot-spring bacterium.","गर्म झरने के जीवाणु का ताप-स्थिर एंजाइम।"),
 ("t3","In blue-white screening, recombinant colonies appear:","नीली-सफ़ेद जाँच में पुनर्योगज कॉलोनियाँ दिखती हैं:",
  ["Blue","White","Red","Colourless and dead"],1,"Insert inactivates the lacZ gene.","इन्सर्ट lacZ जीन को निष्क्रिय करता है।"),
 ("t3","India's first genome-edited rice varieties (2025) include:","भारत की पहली जीनोम-संपादित धान किस्में (2025):",
  ["Pusa Basmati 1121","DRR Dhan 100 (Kamala)","Golden Rice","IR-8"],1,"Released by ICAR along with Pusa DST Rice 1.","ICAR द्वारा, पूसा DST राइस 1 के साथ।"),
 ("t3","Which body approves the release of GM crops in India?","भारत में GM फसलों की स्वीकृति कौन देता है?",
  ["ICAR","GEAC","FSSAI","DBT"],1,"Under MoEFCC.","पर्यावरण मंत्रालय के अधीन।"),
 ("t3","India became the 4th country to achieve space docking through:","भारत किस मिशन से अंतरिक्ष डॉकिंग करने वाला चौथा देश बना?",
  ["Aditya-L1","SpaDeX","Gaganyaan G1","NISAR"],1,"January 2025.","जनवरी 2025।"),
 ("t3","Under the Indian Patents Act, Section 3(d) prevents:","भारतीय पेटेंट अधिनियम की धारा 3(d) रोकती है:",
  ["Compulsory licensing","Evergreening of patents","Copyright violation","GI misuse"],1,"Upheld in Novartis case, 2013.","नोवार्टिस मामला 2013।"),
 ("t4","Higher BOD in a water body indicates:","जलाशय में अधिक BOD दर्शाता है:",
  ["Cleaner water","More organic pollution","More dissolved oxygen","Lower temperature"],1,"Microbes use more O₂ to decompose waste.","अपघटन में अधिक ऑक्सीजन खपत।"),
 ("t4","The Kigali Amendment to the Montreal Protocol deals with:","मॉन्ट्रियल प्रोटोकॉल का किगाली संशोधन संबंधित है:",
  ["CFCs","HFCs","CO₂","Methane"],1,"HFCs are potent greenhouse gases.","HFC शक्तिशाली ग्रीनहाउस गैसें।"),
 ("t4","Environmental clearance for Category-B projects is granted by:","श्रेणी-B परियोजनाओं को पर्यावरण मंज़ूरी देता है:",
  ["MoEFCC","CPCB","SEIAA","NGT"],2,"State Environment Impact Assessment Authority.","राज्य पर्यावरण प्रभाव आकलन प्राधिकरण।"),
 ("t4","The first step of EIA, deciding whether a project needs EIA, is:","EIA का पहला चरण, जिसमें तय होता है कि EIA आवश्यक है या नहीं:",
  ["Scoping","Screening","Appraisal","Monitoring"],1,"Then scoping → public hearing → appraisal.","फिर स्कोपिंग → जन-सुनवाई → मूल्यांकन।"),
 ("t4","The Environment (Protection) Act, 1986 was enacted after:","पर्यावरण संरक्षण अधिनियम 1986 किस घटना के बाद बना?",
  ["Chernobyl disaster","Bhopal gas tragedy","Minamata disease","Stockholm conference only"],1,"Bhopal, December 1984.","भोपाल, दिसंबर 1984।"),
 ("t4","Biomagnification is most associated with:","जैव-आवर्धन सबसे अधिक जुड़ा है:",
  ["Biodegradable waste","DDT and mercury","Oxygen","Nitrogen gas"],1,"Concentration rises up the food chain.","खाद्य शृंखला में ऊपर सांद्रता बढ़ती है।"),
 ("t6","Which remote-sensing sensor can image through clouds and at night?","कौन-सा सेंसर बादलों में और रात में भी चित्र ले सकता है?",
  ["Optical camera","Synthetic Aperture Radar (SAR)","Thermal infrared only","Multispectral scanner"],1,"Active microwave sensor.","सक्रिय माइक्रोवेव सेंसर।"),
 ("t6","Minimum number of satellites needed for a 3-D GPS position fix:","3-D GPS स्थिति हेतु न्यूनतम उपग्रह:",
  ["2","3","4","6"],2,"3 for position + 1 for clock error.","3 स्थिति + 1 घड़ी त्रुटि।"),
 ("t6","NavIC is:","NavIC है:",
  ["A global system of the EU","India's regional navigation satellite system","Japan's regional system","An aviation radar"],1,"7 satellites; India + ~1,500 km.","7 उपग्रह; भारत + ~1,500 किमी।"),
 ("t6","In GIS, a road network is best stored as:","GIS में सड़क नेटवर्क को सबसे उपयुक्त रूप में रखा जाता है:",
  ["Raster grid","Vector lines","Spectral bands","Point cloud only"],1,"Vector = points, lines, polygons.","वेक्टर = बिंदु, रेखा, बहुभुज।"),
 ("t6","CCTNS is implemented by:","CCTNS को कौन लागू करता है?",
  ["CBI","NCRB","NIA","IB"],1,"Links all police stations across India.","देश के सभी थानों को जोड़ता है।"),
 ("t6","'Kavach' in Indian Railways is:","भारतीय रेलवे में 'कवच' है:",
  ["A ticketing app","An automatic train protection (anti-collision) system","A security force","A freight corridor"],1,"Indigenous, developed by RDSO.","स्वदेशी, RDSO द्वारा।"),
 ("t6","Under BNSS, forensic team visit to the crime scene is mandatory for offences punishable with:","BNSS के तहत किन अपराधों में फॉरेंसिक टीम का घटनास्थल पर जाना अनिवार्य है?",
  ["Any punishment","3 years or more","7 years or more","Only death penalty"],2,"Effective 1 July 2024.","1 जुलाई 2024 से लागू।"),
 ("t7","Green hydrogen is produced by:","ग्रीन हाइड्रोजन का उत्पादन होता है:",
  ["Steam methane reforming","Coal gasification","Electrolysis of water using renewable power","Nuclear fission"],2,"Zero-carbon route.","शून्य-कार्बन मार्ग।"),
 ("t7","Target of the National Green Hydrogen Mission by 2030:","2030 तक राष्ट्रीय ग्रीन हाइड्रोजन मिशन का लक्ष्य:",
  ["1 MMT/year","5 MMT/year","10 MMT/year","50 MMT/year"],1,"₹19,744 crore outlay (2023).","₹19,744 करोड़ (2023)।"),
 ("t7","The third stage of India's nuclear programme is based on:","भारत के परमाणु कार्यक्रम का तीसरा चरण आधारित है:",
  ["Natural uranium","Plutonium","Thorium","Deuterium"],2,"Large thorium reserves (monazite sands).","मोनाज़ाइट रेत में विशाल थोरियम।"),
 ("t7","Puga valley is famous for which energy source?","पूगा घाटी किस ऊर्जा स्रोत के लिए प्रसिद्ध है?",
  ["Tidal","Geothermal","Wind","Solar thermal"],1,"Ladakh.","लद्दाख।"),
 ("t7","Highest-grade coal with maximum carbon content is:","सर्वाधिक कार्बन वाला उच्चतम श्रेणी का कोयला:",
  ["Peat","Lignite","Bituminous","Anthracite"],3,"~90% carbon.","~90% कार्बन।"),
 ("t7","Headquarters of the International Solar Alliance:","अंतरराष्ट्रीय सौर गठबंधन का मुख्यालय:",
  ["New Delhi","Gurugram","Paris","Abu Dhabi"],1,"Launched 2015 by India & France.","2015, भारत व फ़्रांस द्वारा।"),
]

L = "ABCD"
tagname = {"t2":"ii","t3":"iii","t4":"iv","t6":"vi","t7":"vii"}
out = []
out.append('''<!-- ================= EXPECTED MCQs ================= -->
<section class="page-break u0">
  <div class="unit" style="background:linear-gradient(120deg,#7c2d12,#be123c)"><div class="no">PRACTICE · अभ्यास</div>
    <h2>Expected MCQs (same pattern as PYQs)</h2>
    <span class="hi">संभावित प्रश्न — पिछले प्रश्नपत्र की शैली में</span>
    <div class="syl">Answer + one-line reason under each · हर प्रश्न के नीचे उत्तर और एक पंक्ति का कारण</div></div>
''')
for i,(u,qe,qh,opts,ci,we,wh) in enumerate(Q,1):
    o = "".join(f"<span>({L[k]}) {html.escape(x)}</span>" for k,x in enumerate(opts))
    out.append(f'''  <div class="q"><div class="meta"><span class="num">{i}</span><span class="tagu {u}">{tagname[u]}</span></div>
    <div class="qe">{html.escape(qe)}</div><div class="qh">{html.escape(qh)}</div>
    <div class="opts">{o}</div>
    <div class="ans">✔ <b class="k">({L[ci]}) {html.escape(opts[ci])}</b> — <span class="small">{html.escape(we)}</span> <span class="hi small">{html.escape(wh)}</span></div></div>
''')
out.append("</section>\n")

# One-liners
ONE = [
 ("Escape velocity of Earth = 11.2 km/s; orbital velocity ≈ 7.9 km/s.","पृथ्वी का पलायन वेग 11.2 किमी/से; कक्षीय वेग ≈ 7.9 किमी/से।"),
 ("Weightlessness = continuous free fall, not absence of gravity.","भारहीनता = निरंतर मुक्त पतन, गुरुत्व का अभाव नहीं।"),
 ("Optical fibre works on total internal reflection; core index > cladding index.","ऑप्टिकल फाइबर – पूर्ण आंतरिक परावर्तन; कोर का अपवर्तनांक क्लैडिंग से अधिक।"),
 ("Digital divide = gap in access to digital technology.","डिजिटल विभाजन = डिजिटल तकनीक तक पहुँच का अंतर।"),
 ("Regulatory gap = law lags behind fast-spreading technology.","नियामक अंतर = कानून तेज़ तकनीक से पीछे।"),
 ("Two's complement: invert bits + 1; 11110110 = −10.","टू'ज़ कॉम्प्लिमेंट: बिट उलटें + 1; 11110110 = −10।"),
 ("Normalization eliminates data redundancy (E.F. Codd).","नॉर्मलाइज़ेशन डेटा रिडंडेंसी हटाता है (ई.एफ. कॉड)।"),
 ("Cyber criminals → money; hacktivists → cause; APTs → espionage; cyber terrorists → fear.","साइबर अपराधी → धन; हैक्टिविस्ट → उद्देश्य; APT → जासूसी; आतंकवादी → भय।"),
 ("Rational agent maximises expected performance measure.","रेशनल एजेंट अपेक्षित प्रदर्शन माप अधिकतम करता है।"),
 ("Dijkstra → shortest path; Kruskal/Prim → minimum spanning tree; Floyd-Warshall → all pairs.","डाइक्स्ट्रा → सबसे छोटा पथ; क्रुस्कल/प्रिम → न्यूनतम विस्तारित वृक्ष; फ़्लॉयड-वॉर्शल → सभी युग्म।"),
 ("Jacobian maps joint velocities to end-effector velocities.","जैकोबियन: जोड़ों के वेग → एंड-इफ़ेक्टर के वेग।"),
 ("Nanoscale = 1–100 nm; key property = high surface-to-volume ratio.","नैनो स्केल = 1–100 nm; मुख्य गुण = उच्च सतह-आयतन अनुपात।"),
 ("Lithography = top-down nano-fabrication; CVD/sol-gel = bottom-up.","लिथोग्राफी = टॉप-डाउन; CVD/सॉल-जेल = बॉटम-अप।"),
 ("First restriction enzyme = Hind II (1970).","पहला प्रतिबंध एंजाइम = हिंड II (1970)।"),
 ("Restriction enzyme cuts; ligase joins; plasmid carries; marker selects; PCR copies.","प्रतिबंध एंजाइम काटता; लाइगेज़ जोड़ता; प्लास्मिड ले जाता; मार्कर चुनता; PCR प्रतियाँ बनाता।"),
 ("Plasmids are good vectors because they self-replicate (own ori).","प्लास्मिड अच्छे वाहक – स्वयं प्रतिकृति (स्वयं का ori)।"),
 ("CRISPR-Cas9 = genome editor from bacterial immune system; Nobel 2020.","CRISPR-Cas9 = जीवाणु प्रतिरक्षा से जीनोम संपादक; नोबेल 2020।"),
 ("Bt cotton (2002) = only commercial GM crop in India; GEAC approves GMOs.","Bt कपास (2002) = एकमात्र व्यावसायिक GM फसल; GEAC स्वीकृति देती है।"),
 ("Chandrayaan-3 landed 23 Aug 2023 near lunar south pole → National Space Day.","चंद्रयान-3: 23 अगस्त 2023, दक्षिणी ध्रुव → राष्ट्रीय अंतरिक्ष दिवस।"),
 ("Patent 20 yrs; copyright life + 60 yrs; trademark & GI 10 yrs renewable.","पेटेंट 20 वर्ष; कॉपीराइट जीवन + 60 वर्ष; ट्रेडमार्क व GI 10 वर्ष (नवीनीकरण योग्य)।"),
 ("Eutrophication root cause = excess N & P; fix = cut nutrient inflow.","सुपोषण का मूल कारण = अतिरिक्त N व P; समाधान = पोषक प्रवाह रोकना।"),
 ("ZLD = all wastewater treated and reused; saves water, no effluent discharge.","ZLD = सारा अपशिष्ट जल उपचारित व पुनः उपयोग।"),
 ("Data centres & crypto mining → carbon footprint and climate change.","डेटा सेंटर व क्रिप्टो माइनिंग → कार्बन फुटप्रिंट व जलवायु परिवर्तन।"),
 ("EIA Notification 2006 under EP Act 1986; Category A → MoEFCC, Category B → SEIAA.","EIA अधिसूचना 2006 (EP अधिनियम 1986); A → MoEFCC, B → SEIAA।"),
 ("EIA stages: Screening → Scoping → Public hearing → Appraisal → Decision → Monitoring.","EIA चरण: स्क्रीनिंग → स्कोपिंग → जन-सुनवाई → मूल्यांकन → निर्णय → निगरानी।"),
 ("GPS segments = space, control, user (no 'independent' segment); min 4 satellites.","GPS खंड = अंतरिक्ष, नियंत्रण, उपयोगकर्ता; न्यूनतम 4 उपग्रह।"),
 ("SAR/radar = active sensor, works at night and through clouds.","SAR/रडार = सक्रिय सेंसर, रात व बादलों में भी।"),
 ("CCTNS (NCRB) links police stations; ICJS links police-courts-prisons-forensics.","CCTNS (NCRB) थानों को जोड़ता; ICJS पुलिस-न्यायालय-जेल-फॉरेंसिक को।"),
 ("Green hydrogen = electrolysis with renewable power; mission target 5 MMT by 2030.","ग्रीन हाइड्रोजन = नवीकरणीय बिजली से विद्युत-अपघटन; 2030 तक 50 लाख टन।"),
 ("India crossed 50% non-fossil installed capacity in 2025; net zero by 2070.","भारत ने 2025 में 50% गैर-जीवाश्म स्थापित क्षमता पार की; नेट ज़ीरो 2070।"),
]
out.append('''<section class="page-break u0">
  <div class="unit" style="background:linear-gradient(120deg,#0f766e,#4338ca)"><div class="no">LAST-DAY REVISION · अंतिम दिन का रिवीज़न</div>
    <h2>30 One-liners to remember</h2><span class="hi">याद रखने योग्य 30 वन-लाइनर</span></div>
  <ol class="oneliners">
''')
for e,h in ONE:
    out.append(f"    <li><span class=\"en\">{html.escape(e)}</span><span class=\"hi\">{html.escape(h)}</span></li>\n")
out.append('''  </ol>
  <div class="box tip" style="margin-top:12px"><span class="lbl">All the best · शुभकामनाएँ</span>
    <p class="en">Read the "why" behind every answer — this paper rewards understanding over rote facts.</p>
    <p class="hi">हर उत्तर के पीछे का "क्यों" समझें — यह प्रश्नपत्र रटने से अधिक समझ को पुरस्कृत करता है।</p></div>
</section>
</body>
</html>
''')
pathlib.Path(__file__).with_name("09_expected.html").write_text("".join(out), encoding="utf-8")
print(len(Q), "MCQs,", len(ONE), "one-liners")
