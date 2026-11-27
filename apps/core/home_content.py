from django.core.cache import cache
from django.templatetags.static import static

from apps.core.content import CORE_VALUES

CACHE_KEY = "hocet_homepage_content"

TEXT_SEED = [
    ("meta_description", "Website", "Maelezo ya ukurasa (meta description)", "HOCET — Hananasif Orphanage Centre. Tunalea, tunaelimisha na kuwapa fursa watoto yatima wa Tanzania.", "HOCET — Hananasif Orphanage Centre. We care for, educate and empower orphaned children in Tanzania.", "long"),
    ("home_title", "Website", "Jina la ukurasa wa nyumbani", "Mwanzo", "Home", "short"),

    ("hero_eyebrow", "Hero", "Kichwa kidogo (mwaka)", "Tangu 2002", "Since 2002", "short"),
    ("hero_centre", "Hero", "Jina la shirika", "Hananasif Orphanage Centre", "Hananasif Orphanage Centre", "short"),
    ("hero_heading_top", "Hero", "Kichwa kikuu - sehemu ya kwanza", "Empowering Vulnerable Children.", "Empowering Vulnerable Children.", "short"),
    ("hero_heading_highlight", "Hero", "Kichwa kikuu - neno la kusisitiza", "", "", "short"),
    ("hero_heading_bottom", "Hero", "Kichwa kikuu - sehemu ya mwisho", "", "", "short"),
    ("hero_intro", "Hero", "Utangulizi wa ukurasa wa nyumbani", "At HOCET, we believe every child deserves to learn, grow, and build a brighter future through education, care, and community support.", "At HOCET, we believe every child deserves to learn, grow, and build a brighter future through education, care, and community support.", "long"),
    ("hero_donate_label", "Hero", "Kitufe: Changia", "Support Our Work", "Support Our Work", "short"),
    ("hero_more_label", "Hero", "Kitufe: Jifunze zaidi", "Discover Our Mission", "Discover Our Mission", "short"),
    ("hero_gallery_label", "Hero", "Lebo ya picha za HOCET", "Picha za HOCET", "HOCET Photos", "short"),
    ("hero_aria_label", "Hero", "Maelezo ya ufikiaji: Karibu", "Karibu HOCET", "Welcome to HOCET", "short"),
    ("hero_slide_aria", "Hero", "Maelezo ya ufikiaji: Onyesha picha", "Onyesha picha ya", "Show image", "short"),

    ("about_eyebrow", "About", "Kichwa kidogo: Kuhusu HOCET", "Welcome to HOCET", "Welcome to HOCET", "short"),
    ("about_title", "About", "Kichwa: Karibu HOCET", "Welcome to Hananasif Orphanage Centre Trust Fund", "Welcome to Hananasif Orphanage Centre Trust Fund", "short"),
    ("about_body1", "About", "Aya ya kwanza ya kuhusu", "Welcome to Hananasif Orphanage Centre Trust Fund (HOCET), an institution established in 2002 with a commitment to improving the lives and future prospects of orphaned and vulnerable children. We believe that every child deserves access to education, guidance, care, and opportunities that enable them to reach their full potential.", "Welcome to Hananasif Orphanage Centre Trust Fund (HOCET), an institution established in 2002 with a commitment to improving the lives and future prospects of orphaned and vulnerable children. We believe that every child deserves access to education, guidance, care, and opportunities that enable them to reach their full potential.", "long"),
    ("about_body2", "About", "Aya ya pili ya kuhusu", "Through our commitment to education and child development, HOCET works to create an environment where children are encouraged to develop academically, socially, morally, and personally. Our institution continues to focus on building a supportive foundation that prepares young people to become responsible citizens and contributors to national development.", "Through our commitment to education and child development, HOCET works to create an environment where children are encouraged to develop academically, socially, morally, and personally. Our institution continues to focus on building a supportive foundation that prepares young people to become responsible citizens and contributors to national development.", "long"),
    ("about_year", "About", "Mwaka wa kuanzishwa", "2002", "2002", "short"),
    ("about_year_note", "About", "Maelezo ya mwaka wa kuanzishwa", "Mwaka HOCET ilipoanzishwa kuwapa watoto matumaini.", "The year HOCET was founded to give children hope.", "long"),
    ("about_point1", "About", "Faida 1", "Elimu", "Education", "short"),
    ("about_point2", "About", "Faida 2", "Malazi na usalama", "Shelter and safety", "short"),
    ("about_point3", "About", "Faida 3", "Afya na lishe bora", "Health and good nutrition", "short"),
    ("about_point4", "About", "Faida 4", "Ujuzi wa maisha", "Life skills", "short"),
    ("about_btn_history", "About", "Kitufe: Historia yetu", "Historia Yetu", "Our History", "short"),
    ("about_btn_contact", "About", "Kitufe: Wasiliana nasi", "Wasiliana Nasi", "Contact Us", "short"),
    ("about_mission_title", "About", "Kichwa: Dhamira", "Dhamira Yetu", "Our Mission", "short"),
    ("about_mission_body", "About", "Maandishi: Dhamira", "To support and empower orphaned and vulnerable children through quality education, responsible care, guidance, and opportunities that promote their personal development, self-reliance, and meaningful participation in society.", "To support and empower orphaned and vulnerable children through quality education, responsible care, guidance, and opportunities that promote their personal development, self-reliance, and meaningful participation in society.", "long"),
    ("about_vision_title", "About", "Kichwa: Maono", "Maono Yetu", "Our Vision", "short"),
    ("about_vision_body", "About", "Maandishi: Maono", "A Tanzania where orphaned and vulnerable children are directly connected to the economy through a healthy, productive, and well-supported community, equipped to become agents of economic transformation and future national leaders.", "A Tanzania where orphaned and vulnerable children are directly connected to the economy through a healthy, productive, and well-supported community, equipped to become agents of economic transformation and future national leaders.", "long"),

    ("projects_eyebrow", "Projects", "Kichwa kidogo: Miradi", "Miradi", "Projects", "short"),
    ("projects_title", "Projects", "Kichwa: Miradi yetu", "Miradi Yetu", "Our Projects", "short"),
    ("projects_lead", "Projects", "Utangulizi wa miradi", "Miradi inayobadilisha maisha ya watoto wetu sasa hivi. Chagua mradi na uchangie leo.", "Projects changing the lives of our children right now. Choose a project and give today.", "long"),
    ("projects_link_label", "Projects", "Kitufe: Ona miradi yote", "Ona Miradi Yote", "View All Projects", "short"),
    ("projects_empty", "Projects", "Ujumbe: Hakuna miradi", "Hakuna miradi inayoonyeshwa kwa sasa. Tafadhali angalia tena hivi karibuni.", "There are no projects to show right now. Please check back soon.", "long"),

    ("stats_eyebrow", "Statistics", "Kichwa kidogo: Takwimu", "Takwimu Zetu", "Our Statistics", "short"),
    ("stats_title", "Statistics", "Kichwa: Takwimu", "Matokeo yanayoonekana katika maisha ya watoto", "Results you can see in children's lives", "short"),
    ("stats_intro", "Statistics", "Utangulizi wa takwimu", "Kila namba hapa ni hadithi ya mtoto aliyepata malezi, elimu na nafasi mpya ya kuandika mustakabali wake.", "Every number here is the story of a child who found care, education and a new chance to write their future.", "long"),
    ("stat1_number", "Statistics", "Namba 1", "20", "20", "short"),
    ("stat1_suffix", "Statistics", "Alama ya namba 1", "+", "+", "short"),
    ("stat1_label", "Statistics", "Lebo ya namba 1", "Miaka ya Huduma", "Years of Service", "short"),
    ("stat1_note", "Statistics", "Maelezo ya namba 1", "Tangu mwaka 2002", "Since 2002", "short"),
    ("stat2_number", "Statistics", "Namba 2", "500", "500", "short"),
    ("stat2_suffix", "Statistics", "Alama ya namba 2", "+", "+", "short"),
    ("stat2_label", "Statistics", "Lebo ya namba 2", "Watoto Waliotunzwa", "Children Cared For", "short"),
    ("stat2_note", "Statistics", "Maelezo ya namba 2", "Malazi, elimu na malezi", "Shelter, education and care", "short"),
    ("stat3_number", "Statistics", "Namba 3", "4", "4", "short"),
    ("stat3_label", "Statistics", "Lebo ya namba 3", "Elimu", "Education", "short"),
    ("stat4_number", "Statistics", "Namba 4", "100", "100", "short"),
    ("stat4_suffix", "Statistics", "Alama ya namba 4", "%", "%", "short"),
    ("stat4_label", "Statistics", "Lebo ya namba 4", "Dhamira kwa Kila Mtoto", "Dedication to Every Child", "short"),
    ("stat4_note", "Statistics", "Maelezo ya namba 4", "Upendo, heshima na fursa", "Love, respect and opportunity", "short"),

    ("values_eyebrow", "Values", "Kichwa kidogo: Maadili", "Our Values", "Our Values", "short"),
    ("values_title", "Values", "Kichwa: Maadili yetu", "Our Core Values", "Our Core Values", "short"),
    ("values_intro", "Values", "Utangulizi wa maadili", "The principles that drive our mission to heal and empower every child.", "The principles that drive our mission to heal and empower every child.", "long"),
    ("values_cta", "Values", "Kitufe: Changia HOCET", "Changia HOCET", "Support HOCET", "short"),
    ("homevalue1_title", "Values", "Thamani 1: Jina", "Compassion", "Compassion", "short"),
    ("homevalue1_body", "Values", "Thamani 1: Maelezo", "We believe in treating every child with kindness, dignity, and understanding.", "We believe in treating every child with kindness, dignity, and understanding.", "long"),
    ("homevalue2_title", "Values", "Thamani 2: Jina", "Integrity", "Integrity", "short"),
    ("homevalue2_body", "Values", "Thamani 2: Maelezo", "We are committed to honesty, accountability, and responsible institutional practices.", "We are committed to honesty, accountability, and responsible institutional practices.", "long"),
    ("homevalue3_title", "Values", "Thamani 3: Jina", "Education", "Education", "short"),
    ("homevalue3_body", "Values", "Thamani 3: Maelezo", "We recognize education as a foundation for personal growth and sustainable development.", "We recognize education as a foundation for personal growth and sustainable development.", "long"),
    ("homevalue4_title", "Values", "Thamani 4: Jina", "Equality", "Equality", "short"),
    ("homevalue4_body", "Values", "Thamani 4: Maelezo", "We believe every child deserves equal opportunities regardless of their background.", "We believe every child deserves equal opportunities regardless of their background.", "long"),
    ("homevalue5_title", "Values", "Thamani 5: Jina", "Responsibility", "Responsibility", "short"),
    ("homevalue5_body", "Values", "Thamani 5: Maelezo", "We encourage discipline, respect, commitment, and responsible citizenship.", "We encourage discipline, respect, commitment, and responsible citizenship.", "long"),
    ("homevalue6_title", "Values", "Thamani 6: Jina", "Empowerment", "Empowerment", "short"),
    ("homevalue6_body", "Values", "Thamani 6: Maelezo", "We strive to equip children with the knowledge, skills, and confidence needed to shape their futures.", "We strive to equip children with the knowledge, skills, and confidence needed to shape their futures.", "long"),

    ("gallery_eyebrow", "Gallery", "Kichwa kidogo: Matunzio", "Gallery", "Gallery", "short"),
    ("gallery_title", "Gallery", "Kichwa: Matunzio", "Nyakati za furaha kutoka HOCET", "Happy moments from HOCET", "short"),
    ("gallery_intro", "Gallery", "Utangulizi wa matunzio", "Picha za wanafunzi, walimu na walezi wakijifunza, wakicheka na kukua pamoja katika mazingira ya HOCET.", "Photos of students, teachers and caregivers learning, laughing and growing together in the HOCET environment.", "long"),
    ("gallery_visit_label", "Gallery", "Kitufe: Tembelea HOCET", "Tembelea HOCET", "Visit HOCET", "short"),
    ("gallery1_title", "Gallery", "Kichwa cha picha 1", "Furaha ya Kila Siku", "Everyday Joy", "short"),
    ("gallery1_note", "Gallery", "Maelezo ya picha 1", "Tabasamu zinazotokana na malezi na upendo.", "Smiles born from care and love.", "short"),
    ("gallery2_title", "Gallery", "Kichwa cha picha 2", "Ushirikiano", "Togetherness", "short"),
    ("gallery3_title", "Gallery", "Kichwa cha picha 3", "Tabasamu", "Smiles", "short"),
    ("gallery4_title", "Gallery", "Kichwa cha picha 4", "Kujifunza", "Learning", "short"),
    ("gallery_visit_title", "Gallery", "Kichwa cha kisanduku cha ziara", "Panga Ziara", "Plan a Visit", "short"),
    ("gallery_visit_note", "Gallery", "Maelezo ya kisanduku cha ziara", "Karibu ujionee maisha ya HOCET.", "Come and see life at HOCET for yourself.", "short"),

    ("founder_eyebrow", "Founder", "Kichwa kidogo: Neno kutoka kwa mwanzilishi", "Neno Kutoka kwa Mwanzilishi", "Word from Founder", "short"),
    ("founder_title", "Founder", "Kichwa: Neno la mwanzilishi", "Kila mtoto ana ndoto. Kazi yetu ni kuhakikisha anapata nafasi ya kuifuatilia.", "Every child has a dream. Our work is to make sure they get the chance to pursue it.", "long"),
    ("founder_quote", "Founder", "Nukuu ya mwanzilishi", "We started HOCET with the belief that love and education can change a child's future. Today, we are grateful to everyone who walks this journey with us.", "We started HOCET with the belief that love and education can change a child's future. Today, we are grateful to everyone who walks this journey with us.", "long"),
    ("founder_org", "Founder", "Jina kamili la shirika", "HOCET — Hananasif Orphanage Centre", "HOCET — Hananasif Orphanage Centre", "short"),
    ("founder_alt_prefix", "Founder", "Maelezo ya picha: Mwanzilishi", "Founder of HOCET", "Founder of HOCET", "short"),
    ("founder_cta", "Founder", "Kitufe: Soma historia yetu", "Soma Historia Yetu", "Read Our Story", "short"),

    ("donate_eyebrow", "Donate", "Kichwa kidogo: Shiriki", "Get Involved", "Get Involved", "short"),
    ("donate_title", "Donate", "Kichwa: Mchango wako", "Mchango wako unabadilisha maisha ya mtoto leo", "Your contribution changes a child's life today", "short"),
    ("donate_intro", "Donate", "Utangulizi wa kuchangia", "Kila mchango unaleta chakula, elimu, dawa na matumaini. Ungana nasi kuwapa watoto wa HOCET mustakabali wenye fursa.", "Every contribution brings food, education, medicine and hope. Join us in giving HOCET children a future full of opportunity.", "long"),
    ("donate_point1", "Donate", "Sehemu inayosaidiwa 1", "Elimu", "Education", "short"),
    ("donate_point2", "Donate", "Sehemu inayosaidiwa 2", "Chakula na afya", "Food and health", "short"),
    ("donate_point3", "Donate", "Sehemu inayosaidiwa 3", "Malezi na usalama", "Care and safety", "short"),
    ("donate_btn", "Donate", "Kitufe: Changia sasa", "Donate Sasa", "Donate Now", "short"),
    ("donate_contact", "Donate", "Kitufe: Wasiliana nasi", "Wasiliana Nasi", "Contact Us", "short"),

    ("contact_eyebrow", "Contact", "Kichwa kidogo: Wasiliana nasi", "Get In Touch", "Get In Touch", "short"),
    ("contact_title", "Contact", "Kichwa: Tuwasiliane leo", "Tuwasiliane leo", "Get in touch today", "short"),
    ("contact_intro", "Contact", "Utangulizi wa mawasiliano", "Karibu kututembelea, kupiga simu au kututumia ujumbe. Timu ya HOCET iko tayari kukusikia na kukujibu.", "You are welcome to visit us, call us or send us a message. The HOCET team is ready to listen and respond.", "long"),
    ("contact_map_title", "Contact", "Jina la ramani", "Ramani ya HOCET — Hananasif, Kinondoni", "HOCET map — Hananasif, Kinondoni", "short"),
    ("contact_map_embed", "Contact", "Kiungo cha ramani (iframe)", "https://www.google.com/maps?q=Hananasif,+Kinondoni,+Dar+es+Salaam,+Tanzania&output=embed", "https://www.google.com/maps?q=Hananasif,+Kinondoni,+Dar+es+Salaam,+Tanzania&output=embed", "short"),
    ("contact_map_link", "Contact", "Kiungo cha ramani (kifungua)", "https://www.google.com/maps?q=Hananasif,+Kinondoni,+Dar+es+Salaam", "https://www.google.com/maps?q=Hananasif,+Kinondoni,+Dar+es+Salaam", "short"),
    ("contact_address_label", "Contact", "Lebo: Anwani", "Anwani", "Address", "short"),
    ("contact_address", "Contact", "Anwani", "Hananasif, Kinondoni\nDar es Salaam", "Hananasif, Kinondoni\nDar es Salaam", "long"),
    ("contact_phone_label", "Contact", "Lebo: Simu", "Simu", "Phone", "short"),
    ("contact_phone", "Contact", "Namba ya simu", "+255 784 396 560", "+255 784 396 560", "short"),
    ("contact_email_label", "Contact", "Lebo: Barua pepe", "Barua Pepe", "Email", "short"),
    ("contact_email", "Contact", "Barua pepe", "info@hocet.or.tz", "info@hocet.or.tz", "short"),
    ("contact_form_title", "Contact", "Kichwa cha fomu", "Tuma ujumbe mfupi", "Send a short message", "short"),
    ("contact_form_intro", "Contact", "Utangulizi wa fomu", "Jaza taarifa zako na tutakujibu haraka iwezekanavyo.", "Fill in your details and we will get back to you as soon as possible.", "long"),
    ("contact_privacy", "Contact", "Ujumbe wa faragha", "Taarifa zako zitahifadhiwa kwa faragha na hazitatumika kwa madhumuni mengine.", "Your information will be kept private and will not be used for other purposes.", "long"),
    ("contact_send_label", "Contact", "Kitufe: Tuma ujumbe", "Tuma Ujumbe", "Send Message", "short"),
    ("contact_phone_href", "Contact", "Kiungo cha simu (tel:)", "tel:+255784396560", "tel:+255784396560", "url"),
    ("contact_email_href", "Contact", "Kiungo cha barua pepe (mailto:)", "mailto:info@hocet.or.tz", "mailto:info@hocet.or.tz", "url"),
    ("contact_hours", "Contact", "Saa za kazi", "Jumatatu – Ijumaa\n08:00 – 17:00", "Monday – Friday\n08:00 – 17:00", "long"),

    ("footer_about", "Header & Footer", "Maandishi ya utangulizi ya chini ya ukurasa", "Hananasif Orphanage Centre Trust Fund (HOCET) is an institution established in 2002 with a commitment to supporting orphaned and vulnerable children through education, care, and opportunities for personal development. Through HOCET Secondary School and its institutional mission, HOCET strives to empower young people to become responsible, productive, and confident members of society.", "Hananasif Orphanage Centre Trust Fund (HOCET) is an institution established in 2002 with a commitment to supporting orphaned and vulnerable children through education, care, and opportunities for personal development. Through HOCET Secondary School and its institutional mission, HOCET strives to empower young people to become responsible, productive, and confident members of society.", "long"),
    ("social_facebook_url", "Header & Footer", "Kiungo cha Facebook", "#", "#", "url"),
    ("social_instagram_url", "Header & Footer", "Kiungo cha Instagram", "#", "#", "url"),
    ("social_youtube_url", "Header & Footer", "Kiungo cha YouTube", "#", "#", "url"),
    ("footer_privacy_url", "Header & Footer", "Kiungo cha Sera ya Faragha", "#", "#", "url"),
    ("footer_terms_url", "Header & Footer", "Kiungo cha Masharti ya Matumizi", "#", "#", "url"),

    ("welcome_title", "About", "Kichwa: Karibu HOCET", "Welcome to HOCET", "Welcome to HOCET", "short"),
    ("welcome_body1", "About", "Aya ya kwanza: Karibu", "HOCET was established in 2002 with a commitment to improving the lives of orphaned and vulnerable children through education, care and opportunity.", "HOCET was established in 2002 with a commitment to improving the lives of orphaned and vulnerable children through education, care and opportunity.", "long"),
    ("welcome_body2", "About", "Aya ya pili: Karibu", "Every child deserves access to education, guidance, care, and opportunities that enable them to reach their full potential.", "Every child deserves access to education, guidance, care, and opportunities that enable them to reach their full potential.", "long"),
    ("commitment_title", "About", "Kichwa: Kujitolea kwetu", "Our Commitment", "Our Commitment", "short"),
    ("commitment_body", "About", "Maandishi: Kujitolea kwetu", "At HOCET, our commitment goes beyond providing access to education. We believe in helping children discover their abilities, develop positive values, and gain the confidence to pursue meaningful opportunities. By investing in children today, we contribute to a stronger and more responsible generation for tomorrow.", "At HOCET, our commitment goes beyond providing access to education. We believe in helping children discover their abilities, develop positive values, and gain the confidence to pursue meaningful opportunities. By investing in children today, we contribute to a stronger and more responsible generation for tomorrow.", "long"),
    ("school_section_title", "About", "Kichwa: Shule yetu", "Our School", "Our School", "short"),
    ("school_section_body", "About", "Maandishi: Shule yetu", "HOCET Secondary School is an important part of our institutional commitment to education. The school provides Ordinary Level Secondary Education from Form One to Form Four, supporting learners in their academic development and preparation for future opportunities.", "HOCET Secondary School is an important part of our institutional commitment to education. The school provides Ordinary Level Secondary Education from Form One to Form Four, supporting learners in their academic development and preparation for future opportunities.", "long"),
    ("cta_title", "Website", "Kichwa: Wito wa kushiriki", "Be Part of a Child's Brighter Future.", "Be Part of a Child's Brighter Future.", "short"),
    ("cta_body", "Website", "Maandishi: Wito wa kushiriki", "Your support, partnership, and commitment can help create opportunities for children who need them most. Join HOCET in making education and a better future more accessible to orphaned and vulnerable children.", "Your support, partnership, and commitment can help create opportunities for children who need them most. Join HOCET in making education and a better future more accessible to orphaned and vulnerable children.", "long"),
    ("cta_donate_label", "Website", "Kitufe: Changia (wito wa kushiriki)", "Donate Now", "Donate Now", "short"),
    ("cta_partner_label", "Website", "Kitufe: Kuwa mshirika", "Become a Partner", "Become a Partner", "short"),
    ("cta_contact_label", "Website", "Kitufe: Wasiliana nasi (wito wa kushiriki)", "Contact Us", "Contact Us", "short"),

    ("nav_home", "Header & Footer", "Kitufe: Nyumbani", "Home", "Home", "short"),
    ("nav_about", "Header & Footer", "Kitufe: Kuhusu Sisi", "About Us", "About Us", "short"),
    ("nav_programs", "Header & Footer", "Kitufe: Programu na Miradi", "Programs & Projects", "Programs & Projects", "short"),
    ("nav_news", "Header & Footer", "Kitufe: Habari na Matukio", "News & Events", "News & Events", "short"),
    ("nav_involved", "Header & Footer", "Kitufe: Shiriki", "Get Involved", "Get Involved", "short"),
    ("nav_contact", "Header & Footer", "Kitufe: Wasiliana", "Contact", "Contact", "short"),
    ("nav_donate", "Header & Footer", "Kitufe: Changia", "Donate Now", "Donate Now", "short"),
    ("nav_staff_login", "Header & Footer", "Kitufe: Ingia kama mtumishi", "Staff Login", "Staff Login", "short"),
    ("nav_tagline", "Header & Footer", "Kichwa kidogo cha nembo", "HANANASIF ORPHANAGE CENTRE", "HANANASIF ORPHANAGE CENTRE", "short"),
    ("nav_language", "Header & Footer", "Lebo ya lugha", "English", "English", "short"),
    ("nav_follow", "Header & Footer", "Lebo: Tufuate", "Tufuate", "Follow Us", "short"),
    ("nav_group_about", "Header & Footer", "Kichwa cha safu: Kuhusu HOCET", "About HOCET", "About HOCET", "short"),
    ("nav_group_governance", "Header & Footer", "Kichwa cha safu: Utawala na Uathiri", "Governance & Impact", "Governance & Impact", "short"),
    ("nav_group_programs", "Header & Footer", "Kichwa cha safu: Programu zetu", "Our Programs", "Our Programs", "short"),
    ("nav_group_projects", "Header & Footer", "Kichwa cha safu: Miradi na Uathiri", "Projects & Impact", "Projects & Impact", "short"),
    ("nav_group_news", "Header & Footer", "Kichwa cha safu: Habari na Sasisho", "News & Updates", "News & Updates", "short"),
    ("nav_group_gallery", "Header & Footer", "Kichwa cha safu: Matunzio na Matukio", "Galleries & Events", "Galleries & Events", "short"),
    ("nav_group_school", "Header & Footer", "Kichwa cha safu: Shule ya Sekondari", "HOCET SECONDARY", "HOCET SECONDARY", "short"),
    ("nav_group_involved", "Header & Footer", "Kichwa cha safu: Shiriki", "Get Involved", "Get Involved", "short"),
    ("nav_read_all_news", "Header & Footer", "Kitufe: Soma habari zote", "Read All News", "Read All News", "short"),
    ("nav_support_work", "Header & Footer", "Kitufe: Saidia kazi yetu", "Support Our Work", "Support Our Work", "short"),
    ("nav_our_history", "Header & Footer", "Kiungo: Historia Yetu", "Our History", "Our History", "short"),
    ("nav_who_we_are", "Header & Footer", "Kiungo: Who We Are", "Who We Are", "Who We Are", "short"),
    ("nav_mission_vision", "Header & Footer", "Kiungo: Dhamira na Maono", "Mission & Vision", "Mission & Vision", "short"),
    ("nav_leadership", "Header & Footer", "Kiungo: Uongozi", "Our Leadership", "Our Leadership", "short"),
    ("nav_board", "Header & Footer", "Kiungo: Bodi ya Wadhamini", "Board of Trustees", "Board of Trustees", "short"),
    ("nav_legal", "Header & Footer", "Kiungo: Leseni na Usajili", "Legal & Registration", "Legal & Registration", "short"),
    ("nav_transparency", "Header & Footer", "Kiungo: Uwazi", "Transparency", "Transparency", "short"),
    ("nav_child_protection", "Header & Footer", "Kiungo: Ulinzi wa Mtoto", "Child Protection", "Child Protection", "short"),
    ("nav_impact", "Header & Footer", "Kiungo: Uathiri Wetu", "Our Impact", "Our Impact", "short"),
    ("nav_all_programs", "Header & Footer", "Kiungo: Programu zote", "All Programs", "All Programs", "short"),
    ("nav_school_projects", "Header & Footer", "Kiungo: Miradi ya Shule", "School Projects", "School Projects", "short"),
    ("nav_latest_news", "Header & Footer", "Kiungo: Habari za Karibuni", "Latest News", "Latest News", "short"),
    ("nav_events", "Header & Footer", "Kiungo: Matukio", "Events", "Events", "short"),
    ("nav_announcements", "Header & Footer", "Kiungo: Matangazo", "Announcements", "Announcements", "short"),
    ("nav_success_stories", "Header & Footer", "Kiungo: Hadithi za Mafanikio", "Success Stories", "Success Stories", "short"),
    ("nav_photo_gallery", "Header & Footer", "Kiungo: Matunzio ya Picha", "Photo Gallery", "Photo Gallery", "short"),
    ("nav_video_gallery", "Header & Footer", "Kiungo: Matunzio ya Video", "Video Gallery", "Video Gallery", "short"),
    ("nav_school_overview", "Header & Footer", "Kiungo: Muhtasari wa Shule", "School Overview", "School Overview", "short"),
    ("nav_academic_programs", "Header & Footer", "Kiungo: Programu za Kielimu", "Academic Programs", "Academic Programs", "short"),
    ("nav_teaching_learning", "Header & Footer", "Kiungo: Kufundisha na Kujifunza", "Teaching & Learning", "Teaching & Learning", "short"),
    ("nav_student_life", "Header & Footer", "Kiungo: Maisha ya Wanafunzi", "Student Life", "Student Life", "short"),
    ("nav_admissions", "Header & Footer", "Kiungo: Udahili", "Admissions", "Admissions", "short"),
    ("nav_calendar", "Header & Footer", "Kiungo: Kalenda ya Kiakademia", "Academic Calendar", "Academic Calendar", "short"),
    ("nav_volunteer", "Header & Footer", "Kiungo: Kujitolea", "Volunteer", "Volunteer", "short"),
    ("nav_partner", "Header & Footer", "Kiungo: Kuwa Mshirika", "Become a Partner", "Become a Partner", "short"),
    ("nav_fundraising", "Header & Footer", "Kiungo: Ukusanyaji Fedha", "Fundraising", "Fundraising", "short"),
    ("nav_program_child_welfare", "Header & Footer", "Kiungo: Ustawi wa Mtoto", "Child Welfare & Care", "Child Welfare & Care", "short"),
    ("nav_program_education", "Header & Footer", "Kiungo: Msaada wa Elimu", "Education Support", "Education Support", "short"),
    ("nav_program_health", "Header & Footer", "Kiungo: Afya na Lishe", "Health & Nutrition", "Health & Nutrition", "short"),
    ("nav_program_outreach", "Header & Footer", "Kiungo: Ufikiaji wa Jamii", "Community Outreach", "Community Outreach", "short"),
    ("nav_program_development", "Header & Footer", "Kiungo: Miradi ya Maendeleo", "Development Projects", "Development Projects", "short"),
    ("nav_program_child_welfare_label", "Header & Footer", "Kiungo: Ustawi wa Mtoto (shule)", "Child Welfare", "Child Welfare", "short"),

    ("footer_tagline", "Header & Footer", "Kauli mbiu ya chini ya ukurasa", "Empowering orphaned and vulnerable children through education, care, and opportunities for a brighter future.", "Empowering orphaned and vulnerable children through education, care, and opportunities for a brighter future.", "long"),
    ("footer_address", "Header & Footer", "Anwani ya chini ya ukurasa", "Hananasif, Kinondoni, Dar es Salaam, Tanzania", "Hananasif, Kinondoni, Dar es Salaam, Tanzania", "short"),
    ("footer_about_heading", "Header & Footer", "Kichwa: Kuhusu HOCET", "About HOCET", "About HOCET", "short"),
    ("footer_organization", "Header & Footer", "Kichwa: Shirika", "Organization", "Organization", "short"),
    ("footer_get_involved", "Header & Footer", "Kichwa: Shiriki", "Get Involved", "Get Involved", "short"),
    ("footer_resources", "Header & Footer", "Kichwa: Rasilimali", "Resources", "Resources", "short"),
    ("footer_legal", "Header & Footer", "Kichwa: Kisheria", "Legal", "Legal", "short"),
    ("footer_bottom", "Header & Footer", "Kauli ya chini kabisa", "Building Hope. Empowering Children. Transforming Futures.", "Building Hope. Empowering Children. Transforming Futures.", "short"),
    ("footer_about_link", "Header & Footer", "Kiungo: Kuhusu HOCET", "About HOCET", "About HOCET", "short"),
    ("footer_annual_reports", "Header & Footer", "Kiungo: Ripoti za Mwaka", "Annual Reports", "Annual Reports", "short"),
    ("footer_financial_reports", "Header & Footer", "Kiungo: Ripoti za Fedha", "Financial Reports", "Financial Reports", "short"),
    ("footer_project_reports", "Header & Footer", "Kiungo: Ripoti za Miradi", "Project Reports", "Project Reports", "short"),
    ("footer_publications", "Header & Footer", "Kiungo: Machapisho", "Publications", "Publications", "short"),
    ("footer_downloads", "Header & Footer", "Kiungo: Vipakuliwa", "Downloads", "Downloads", "short"),
    ("footer_privacy_policy", "Header & Footer", "Kiungo: Sera ya Faragha", "Privacy Policy", "Privacy Policy", "short"),
    ("footer_child_policy", "Header & Footer", "Kiungo: Sera ya Ulinzi wa Mtoto", "Child Protection Policy", "Child Protection Policy", "short"),
    ("footer_safeguarding_policy", "Header & Footer", "Kiungo: Sera ya Ulinzi", "Safeguarding Policy", "Safeguarding Policy", "short"),
    ("footer_donate", "Header & Footer", "Kiungo: Changia", "Donate", "Donate", "short"),
    ("footer_sponsor_child", "Header & Footer", "Kiungo: Fadhili Mtoto", "Sponsor a Child", "Sponsor a Child", "short"),
    ("footer_terms_conditions", "Header & Footer", "Kiungo: Masharti na Sheria", "Terms & Conditions", "Terms & Conditions", "short"),
    ("footer_legal_policies", "Header & Footer", "Kichwa: Kisheria na Sera", "Legal & Policies", "Legal & Policies", "short"),
    ("footer_copyright", "Header & Footer", "Hakimiliki", "© Hananasif Orphanage Centre Trust Fund (HOCET). All Rights Reserved.", "© Hananasif Orphanage Centre Trust Fund (HOCET). All Rights Reserved.", "short"),

    ("donate_heading", "Donate", "Kichwa: Fanya tofauti leo", "Make a Difference Today.", "Make a Difference Today.", "short"),
    ("donate_reports_label", "Donate", "Kitufe: Angalia ripoti", "View Annual & Financial Reports", "View Annual & Financial Reports", "short"),
    ("donate_why_heading", "Donate", "Kichwa: Kwa nini mchango wako ni muhimu", "Why Your Support Matters", "Why Your Support Matters", "short"),
    ("donate_supports_heading", "Donate", "Kichwa: Mchango wako unasaidia nini", "What Your Donation Supports", "What Your Donation Supports", "short"),
    ("donate_methods_heading", "Donate", "Kichwa: Njia za kuchangia", "Ways to Give", "Ways to Give", "short"),
    ("donate_accounting_heading", "Donate", "Kichwa: Michango inahisabiwaje", "How Donations Are Accounted For", "How Donations Are Accounted For", "short"),
    ("donate_why1", "Donate", "Sababu 1", "Your contribution can help create opportunities for children who need educational support and assistance.", "Your contribution can help create opportunities for children who need educational support and assistance.", "long"),
    ("donate_why2", "Donate", "Sababu 2", "At HOCET, we believe that every contribution, regardless of its size, can become part of a greater effort to improve children's opportunities and strengthen institutional programs.", "At HOCET, we believe that every contribution, regardless of its size, can become part of a greater effort to improve children's opportunities and strengthen institutional programs.", "long"),
    ("donate_why3", "Donate", "Sababu 3", "We welcome responsible donations and encourage supporters to contact our administration for verified donation procedures, available needs, and official payment information.", "We welcome responsible donations and encourage supporters to contact our administration for verified donation procedures, available needs, and official payment information.", "long"),
    ("donate_support1", "Donate", "Kinachosaidiwa 1", "Quality education at HOCET Secondary School, including books and uniforms.", "Quality education at HOCET Secondary School, including books and uniforms.", "long"),
    ("donate_support2", "Donate", "Kinachosaidiwa 2", "Care, guidance and a safe, supportive environment for orphaned and vulnerable children.", "Care, guidance and a safe, supportive environment for orphaned and vulnerable children.", "long"),
    ("donate_support3", "Donate", "Kinachosaidiwa 3", "Health, hygiene and nutrition activities that support learning and growth.", "Health, hygiene and nutrition activities that support learning and growth.", "long"),
    ("donate_support4", "Donate", "Kinachosaidiwa 4", "Practical school projects that help students learn self-reliance.", "Practical school projects that help students learn self-reliance.", "long"),
    ("donate_method1", "Donate", "Njia 1", "Airtel Money: +255 784 396 560 (Hezekia Mwalugaja).", "Airtel Money: +255 784 396 560 (Hezekia Mwalugaja).", "long"),
    ("donate_method2", "Donate", "Njia 2", "YAS/Tigo Pesa: +255 712 396 560 (Hezekia Mwalugaja).", "YAS/Tigo Pesa: +255 712 396 560 (Hezekia Mwalugaja).", "long"),
    ("donate_method3", "Donate", "Njia 3", "Vodacom M-Pesa: +255 673 292 994 (HOCET Office).", "Vodacom M-Pesa: +255 673 292 994 (HOCET Office).", "long"),
    ("donate_method4", "Donate", "Njia 4", "Online pledges through the Donate page on this website.", "Online pledges through the Donate page on this website.", "long"),
    ("donate_accounting1", "Donate", "Uhasibu 1", "HOCET practices responsible institutional management, transparency and accountability in the use of resources entrusted to the organisation.", "HOCET practices responsible institutional management, transparency and accountability in the use of resources entrusted to the organisation.", "long"),
    ("donate_accounting2", "Donate", "Uhasibu 2", "Supporters can request receipts and refer to the approved Annual, Financial and Project Reports published on our Transparency & Accountability page.", "Supporters can request receipts and refer to the approved Annual, Financial and Project Reports published on our Transparency & Accountability page.", "long"),
    ("donate_accounting3", "Donate", "Uhasibu 3", "Child sponsorship is coordinated through the institution so that support is allocated responsibly and children's identities, privacy and dignity are protected.", "Child sponsorship is coordinated through the institution so that support is allocated responsibly and children's identities, privacy and dignity are protected.", "long"),
    ("school_leadership_heading", "About", "Kichwa: Uongozi wa Shule", "School Leadership", "School Leadership", "short"),
    ("team_subject_label", "About", "Lebo: Somu", "Subject:", "Subject:", "short"),

    ("impact_empty", "Impact", "Ujumbe: Hakuna takwimu", "Impact figures will be published here soon.", "Impact figures will be published here soon.", "long"),
    ("impact_area1_title", "Impact", "Kichwa: Maendeleo ya Elimu", "Educational Development", "Educational Development", "short"),
    ("impact_area1_body", "Impact", "Maelezo: Maendeleo ya Elimu", "Ordinary Level Secondary Education from Form One to Form Four at HOCET Secondary School.", "Ordinary Level Secondary Education from Form One to Form Four at HOCET Secondary School.", "long"),
    ("impact_area2_title", "Impact", "Kichwa: Maendeleo ya Mtoto", "Child Development", "Child Development", "short"),
    ("impact_area2_body", "Impact", "Maelezo: Maendeleo ya Mtoto", "Confidence, discipline, responsibility and positive values for future opportunities.", "Confidence, discipline, responsibility and positive values for future opportunities.", "long"),
    ("impact_area3_title", "Impact", "Kichwa: Ushiriki wa Jamii", "Community Engagement", "Community Engagement", "short"),
    ("impact_area3_body", "Impact", "Maelezo: Ushiriki wa Jamii", "Cooperation and collective responsibility so vulnerable children can access opportunities.", "Cooperation and collective responsibility so vulnerable children can access opportunities.", "long"),
    ("impact_area4_title", "Impact", "Kichwa: Ukuaji wa Taasisi", "Institutional Growth", "Institutional Growth", "short"),
    ("impact_area4_body", "Impact", "Maelezo: Ukuaji wa Taasisi", "Stronger institutional capacity, better education and sustainable stakeholder relationships.", "Stronger institutional capacity, better education and sustainable stakeholder relationships.", "long"),
    ("impact_reports_label", "Impact", "Kitufe: Tazama ripoti", "See Annual & Financial Reports", "See Annual & Financial Reports", "short"),

    ("program_objectives_label", "Programs", "Kichwa: Malengo", "Objectives", "Objectives", "short"),
    ("program_beneficiaries_label", "Programs", "Kichwa: Walengwa", "Beneficiaries", "Beneficiaries", "short"),
    ("program_activities_label", "Programs", "Kichwa: Shughuli", "Activities", "Activities", "short"),
    ("program_achievements_label", "Programs", "Kichwa: Mafanikio", "Achievements", "Achievements", "short"),
    ("program_explore_title", "Programs", "Kichwa: Programu nyingine", "Explore Other Programs", "Explore Other Programs", "short"),
    ("program_view_all_label", "Programs", "Kitufe: Programu zote", "View All Programs", "View All Programs", "short"),
    ("program_support_label", "Programs", "Kitufe: Saidia kazi hii", "Support This Work", "Support This Work", "short"),

    ("work_empty", "Programs", "Ujumbe: Hakuna programu", "Programs will be published here soon.", "Programs will be published here soon.", "long"),
    ("work_cta_title", "Programs", "Kichwa: Saidia kazi muhimu", "Support the Work That Matters Most.", "Support the Work That Matters Most.", "short"),
    ("work_cta_body", "Programs", "Maelezo: Saidia kazi muhimu", "Your support strengthens education, care and opportunity for orphaned and vulnerable children.", "Your support strengthens education, care and opportunity for orphaned and vulnerable children.", "long"),

    ("transparency_cat1_title", "Impact", "Kichwa: Ripoti za Mwaka", "Annual Reports", "Annual Reports", "short"),
    ("transparency_cat1_body", "Impact", "Maelezo: Ripoti za Mwaka", "Institutional activities, developments, progress, challenges and key achievements.", "Institutional activities, developments, progress, challenges and key achievements.", "long"),
    ("transparency_cat2_title", "Impact", "Kichwa: Ripoti za Fedha", "Financial Reports", "Financial Reports", "short"),
    ("transparency_cat2_body", "Impact", "Maelezo: Ripoti za Fedha", "Approved financial reports and information on the use of institutional resources.", "Approved financial reports and information on the use of institutional resources.", "long"),
    ("transparency_cat3_title", "Impact", "Kichwa: Ripoti za Miradi", "Project Reports", "Project Reports", "short"),
    ("transparency_cat3_body", "Impact", "Maelezo: Ripoti za Miradi", "Objectives, activities, implementation progress, challenges and outcomes of projects.", "Objectives, activities, implementation progress, challenges and outcomes of projects.", "long"),
    ("transparency_cat4_title", "Impact", "Kichwa: Nyaraka za Utawala", "Governance Documents", "Governance Documents", "short"),
    ("transparency_cat4_body", "Impact", "Maelezo: Nyaraka za Utawala", "Policies and institutional information supporting responsible decision-making.", "Policies and institutional information supporting responsible decision-making.", "long"),
    ("transparency_docs_title", "Impact", "Kichwa: Nyaraka na Machapisho", "Documents & Publications", "Documents & Publications", "short"),
    ("transparency_coming_soon", "Impact", "Lebo: Nyaraka zinakuja", "Document coming soon", "Document coming soon", "short"),
    ("transparency_empty_title", "Impact", "Kichwa: Hakuna nyaraka", "No documents published yet.", "No documents published yet.", "short"),
    ("transparency_empty_body", "Impact", "Maelezo: Hakuna nyaraka", "Approved reports will appear here as soon as they are published.", "Approved reports will appear here as soon as they are published.", "long"),
    ("transparency_safeguarding_title", "Impact", "Kichwa: Ulinzi wa Mtoto", "Child Protection & Safeguarding", "Child Protection & Safeguarding", "short"),
    ("transparency_safeguarding_body", "Impact", "Maelezo: Ulinzi wa Mtoto", "Read our safeguarding principles, reporting procedures and child protection contacts.", "Read our safeguarding principles, reporting procedures and child protection contacts.", "long"),
    ("transparency_read_policy", "Impact", "Kitufe: Soma sera", "Read the Policy", "Read the Policy", "short"),

    ("payment_mixx_by_yas", "Donate", "Jina: Mixx by Yas", "Mixx by Yas", "Mixx by Yas", "short"),
    ("payment_crdb_bank", "Donate", "Jina: CRDB Bank", "CRDB Bank", "CRDB Bank", "short"),
    ("payment_nmb_bank", "Donate", "Jina: NMB Bank", "NMB Bank", "NMB Bank", "short"),
    ("payment_maendeleo_bank", "Donate", "Jina: Maendeleo Bank", "Maendeleo Bank", "Maendeleo Bank", "short"),
    ("payment_account_holder", "Donate", "Jina la akaunti", "HOCET — Hananasif Orphanage Centre", "HOCET — Hananasif Orphanage Centre", "short"),
    ("payment_branch_kinondoni", "Donate", "Tawi: Kinondoni", "Kinondoni", "Kinondoni", "short"),
    ("payment_branch_mwananyamala", "Donate", "Tawi: Mwananyamala", "Mwananyamala", "Mwananyamala", "short"),
    ("payment_mastercard", "Donate", "Lebo: MasterCard", "MasterCard", "MasterCard", "short"),
    ("payment_mixx_number", "Donate", "Namba ya Mixx by Yas", "+255 753 123 456", "+255 753 123 456", "short"),
    ("payment_crdb_account", "Donate", "Namba ya akaunti CRDB", "0150 1234 5678 00", "0150 1234 5678 00", "short"),
    ("payment_nmb_account", "Donate", "Namba ya akaunti NMB", "2010 1234 5678 90", "2010 1234 5678 90", "short"),
    ("payment_maendeleo_account", "Donate", "Namba ya akaunti Maendeleo", "0123 4567 8901 23", "0123 4567 8901 23", "short"),
    ("payment_whatsapp_url", "Donate", "Kiungo cha WhatsApp", "https://wa.me/255784396560", "https://wa.me/255784396560", "url"),
    ("payment_whatsapp_label", "Donate", "Lebo: WhatsApp", "WhatsApp", "WhatsApp", "short"),
    ("payment_mpesa_label", "Donate", "Lebo: M-Pesa", "M-Pesa", "M-Pesa", "short"),
    ("payment_tigo_label", "Donate", "Lebo: Tigo Pesa", "Tigo Pesa", "Tigo Pesa", "short"),
    ("payment_airtel_label", "Donate", "Lebo: Airtel Money", "Airtel Money", "Airtel Money", "short"),
    ("payment_halopesa_label", "Donate", "Lebo: Halopesa", "Halopesa", "Halopesa", "short"),
]

IMAGE_SEED = [
    ("hero_fallback", "Hero", "Picha ya asili ya slider (ikiwa hakuna slide", "img/hero/hero-1.jpg", "", ""),
    ("about_photo", "About", "Picha ya sehemu ya Kuhusu", "img/hero/hero-4.jpg", "Watoto wa HOCET wakifurahia kipindi cha kujifunza pamoja", "HOCET children enjoying learning together"),
    ("gallery_photo1", "Gallery", "Picha ya matunzio 1", "img/hero/hero-1.jpg", "Watoto wa HOCET wakicheka na kuonyesha ishara ya amani", "HOCET children laughing and showing a peace sign"),
    ("gallery_photo2", "Gallery", "Picha ya matunzio 2", "img/hero/hero-2.jpg", "Watoto wa HOCET wakiwa pamoja nje ya madarasa", "HOCET children together outside the classrooms"),
    ("gallery_photo3", "Gallery", "Picha ya matunzio 3", "img/hero/hero-3.jpg", "Watoto wakifurahia muda wa pamoja katika kituo cha HOCET", "Children enjoying time together at the HOCET centre"),
    ("gallery_photo4", "Gallery", "Picha ya matunzio 4", "img/hero/hero-4.jpg", "Wanafunzi wa HOCET wakimsikiliza mwalimu darasani", "HOCET students listening to a teacher in class"),
    ("logo_blue", "Header & Footer", "Nembo ya HOCET (buluu)", "images/logos/hocet_blue_logo.png", "", ""),
    ("logo_white", "Header & Footer", "Nembo ya HOCET (nyeupe)", "images/logos/hocet_white_logo.png", "", ""),
]

VALUE_SEED = list(CORE_VALUES)

SECTIONS = [
    ("Header & Footer", "Vichwa na Miguu (Kila Ukurasa)"),
    ("Website", "Website & SEO"),
    ("Hero", "Hero / Sehemu ya kwanza"),
    ("About", "Kuhusu HOCET"),
    ("Projects", "Miradi"),
    ("Statistics", "Takwimu"),
    ("Values", "Maadili yetu"),
    ("Gallery", "Matunzio"),
    ("Founder", "Neno la Mwanzilishi"),
    ("Donate", "Kuchangia"),
    ("Impact", "Uathiri Wetu"),
    ("Programs", "Programu"),
    ("Contact", "Mawasiliano"),
]

PUBLIC_HOME_SECTIONS = [
    ("hero", "Hero slider"),
    ("about", "About us"),
    ("commitment", "Commitment & our school"),
    ("projects", "Projects"),
    ("stats", "Statistics"),
    ("values", "Our values"),
    ("gallery", "Gallery"),
    ("founder", "Word from the founder"),
    ("donate", "Donate"),
    ("cta", "Get involved"),
    ("contact", "Contact"),
]


def _resolve_default(path):
    if path.startswith(("http://", "https://", "/")):
        return path
    return static(path)


def get_texts():
    from .models import HomeText

    data = cache.get(CACHE_KEY + ":texts")
    if data is None:
        stored = {obj.key: obj for obj in HomeText.objects.all()}
        data = {}
        for key, _section, _label, sw, en, _kind in TEXT_SEED:
            obj = stored.get(key)
            data[key] = {
                "sw": obj.value if obj and obj.value else sw,
                "en": obj.value_en if obj and obj.value_en else (obj.value if obj else en),
            }
        cache.set(CACHE_KEY + ":texts", data, 300)
    return data


def text_value(key, default=""):
    entry = get_texts().get(key)
    if not entry:
        return default
    return entry["en"]


def get_images():
    from .models import HomeImage

    data = cache.get(CACHE_KEY + ":images")
    if data is None:
        stored = {obj.key: obj for obj in HomeImage.objects.all()}
        data = {}
        for key, _section, _label, default, alt_sw, alt_en in IMAGE_SEED:
            obj = stored.get(key)
            url = obj.image.url if obj and obj.image else _resolve_default(default)
            data[key] = {
                "url": url,
                "alt_sw": obj.alt if obj and obj.alt else alt_sw,
                "alt_en": obj.alt_en if obj and obj.alt_en else (obj.alt if obj else alt_en),
            }
        cache.set(CACHE_KEY + ":images", data, 300)
    return data


def image_url(key):
    entry = get_images().get(key)
    return entry["url"] if entry else ""


def image_alt(key):
    entry = get_images().get(key)
    if not entry:
        return ""
    return entry["alt_en"]


def get_core_values():
    from .models import HomeValue

    data = cache.get(CACHE_KEY + ":values")
    if data is None:
        stored = {obj.pk: obj for obj in HomeValue.objects.all()}
        data = []
        for index, seed in enumerate(VALUE_SEED, start=1):
            obj = stored.get(index)
            if obj:
                title = obj.title_en or obj.title
                body = obj.body_en or obj.body
                icon = obj.icon or seed["icon"]
            else:
                title, body, icon = seed["title"], seed["body"], seed["icon"]
            data.append({"icon": icon, "title": title, "body": body})
        cache.set(CACHE_KEY + ":values", data, 300)
    return data


def clear_cache():
    cache.delete_many(
        [CACHE_KEY + ":texts", CACHE_KEY + ":images", CACHE_KEY + ":values"]
    )
