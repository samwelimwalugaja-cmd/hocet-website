from django.core.management.base import BaseCommand

from apps.core.models import FAQ


FAQ_DATA = [
    (
        "What is HOCET?",
        "HOCET (Hananasif Orphanage Centre) was founded in 2002 by Hezekia Mwalugaja. It started as a day center for 30 orphaned children in Hananasif, Dar es Salaam.",
        "HOCET ni nini?",
        "HOCET (Hananasif Orphanage Centre) ilianzishwa mwaka 2002 na Hezekia Mwalugaja. Ilianza kama kituo cha mchana kwa watoto yatima 30 huko Hananasif, Dar es Salaam.",
    ),
    (
        "What does HOCET stand for?",
        "HOCET stands for Hananasif Orphanage Centre.",
        "HOCET inasimamia nini?",
        "HOCET inasimamia Hananasif Orphanage Centre (Kituo cha Yatima cha Hananasif).",
    ),
    (
        "Who founded HOCET?",
        "HOCET was founded by Hezekia Mwalugaja in 2002.",
        "Nani alianzisha HOCET?",
        "HOCET ilianzishwa na Hezekia Mwalugaja mwaka 2002.",
    ),
    (
        "When was HOCET founded?",
        "HOCET was founded in 2002.",
        "HOCET ilianzishwa lini?",
        "HOCET ilianzishwa mwaka 2002.",
    ),
    (
        "Where is HOCET located?",
        "HOCET is located in Hananasif, Kinondoni, Dar es Salaam, Tanzania.",
        "HOCET iko wapi?",
        "HOCET iko Hananasif, Kinondoni, Dar es Salaam, Tanzania.",
    ),
    (
        "How did HOCET start?",
        "HOCET started in 2002 as a day center for 30 orphaned children in Hananasif, Dar es Salaam.",
        "HOCET ilianzaje?",
        "HOCET ilianza mwaka 2002 kama kituo cha mchana kwa watoto yatima 30 huko Hananasif, Dar es Salaam.",
    ),
    (
        "What is the mission of HOCET?",
        "The mission is to heal the broken minds and hearts of Tanzania's orphaned and vulnerable children and empower them with physical, emotional, spiritual and educational tools.",
        "Dhamira ya HOCET ni nini?",
        "Dhamira ya HOCET ni kuponya akili na mioyo iliyovunjika ya watoto yatima na watoto walio katika mazingira hatarishi nchini Tanzania, na kuwapa zana za kimwili, kihisia, kiroho na kielimu.",
    ),
    (
        "What are the core values of HOCET?",
        "The core values are Community, Hard Work, Sustainability, Accountability, Faith, Good Stewardship and Academic Excellence.",
        "Thamani za msingi za HOCET ni zipi?",
        "Thamani za msingi za HOCET ni: Jamii, Kazi Ngumu, Uendelevu, Uwajibikaji, Imani, Usimamizi Bora, na Ubora wa Kielimu.",
    ),
    (
        "Is HOCET a school or an organisation?",
        "HOCET is the parent organisation. HOCET Secondary School (HSS) is its secondary school.",
        "HOCET ni shule au taasisi?",
        "HOCET ni taasisi mama. HOCET Secondary School (HSS) ni shule yake ya sekondari.",
    ),
    (
        "What is HOCET Secondary School?",
        "HOCET Secondary School (HSS) is the secondary school of HOCET, co-founded with Kujali International in 2007. It offers free boarding education for orphaned and vulnerable youth.",
        "HOCET Secondary School ni nini?",
        "HOCET Secondary School (HSS) ni shule ya sekondari ya HOCET, iliyoanzishwa kwa ushirikiano na Kujali International mwaka 2007. Hutoa elimu ya bure ya bweni kwa vijana yatima na walio katika mazingira hatarishi.",
    ),
    (
        "When was HOCET Secondary School founded?",
        "HOCET Secondary School was founded in 2007.",
        "HOCET Secondary School ilianzishwa lini?",
        "HOCET Secondary School ilianzishwa mwaka 2007.",
    ),
    (
        "Who co-founded HOCET Secondary School?",
        "HOCET Secondary School was co-founded by HOCET and Kujali International.",
        "Nani waliianzisha HOCET Secondary School?",
        "HOCET Secondary School ilianzishwa kwa ushirikiano kati ya HOCET na Kujali International.",
    ),
    (
        "Is education at HOCET Secondary School free?",
        "Yes. HSS provides free, high-quality secondary boarding education to orphaned and vulnerable youth.",
        "Elimu katika HOCET Secondary School ni ya bure?",
        "Ndiyo. HSS hutoa elimu ya bure ya ubao wa sekondari kwa vijana yatima na walio katika mazingira hatarishi.",
    ),
    (
        "What levels does HOCET Secondary School offer?",
        "HSS offers Form 1 to Form 4 secondary education.",
        "HOCET Secondary School inatoa madarasa gani?",
        "HSS inatoa elimu ya sekondari kutoka Form 1 hadi Form 4.",
    ),
    (
        "What do students receive at HOCET Secondary School?",
        "Students receive accommodation, meals, books and uniforms as part of their free boarding education.",
        "Wanafunzi wanapata nini katika HOCET Secondary School?",
        "Wanafunzi wanapata malazi, chakula, vitabu na sare kama sehemu ya elimu yao ya bure ya bweni.",
    ),
    (
        "Who can be admitted to HOCET Secondary School?",
        "Admissions prioritise orphans and vulnerable children with household income below 20,000 Tsh per month.",
        "Nani anaweza kukubaliwa katika HOCET Secondary School?",
        "Uandikishaji unawatanguliza watoto yatima na walio katika mazingira hatarishi wenye kipato cha kaya chini ya Tsh 20,000 kwa mwezi.",
    ),
    (
        "Are girls admitted to HOCET Secondary School?",
        "Yes. At least 50% of the students at HSS are girls.",
        "Wasichana wanakubaliwa katika HOCET Secondary School?",
        "Ndiyo. Angalau asilimia 50 ya wanafunzi wa HSS ni wasichana.",
    ),
    (
        "What is the household income requirement for admission?",
        "Priority is given to children with household income below 20,000 Tsh per month.",
        "Kipato cha kaya kinachotakiwa kwa uandikishaji ni kimegapi?",
        "Kipaumbele kinatolewa kwa watoto wenye kipato cha kaya chini ya Tsh 20,000 kwa mwezi.",
    ),
    (
        "What agricultural projects does HOCET Secondary School have?",
        "The school has poultry, horticulture, dairy cattle and pig farming projects.",
        "HOCET Secondary School ina miradi gani ya kilimo?",
        "Shule ina miradi ya ufugaji wa kuku, kilimo cha bustani, ng'ombe wa maziwa na ufugaji wa nguruwe.",
    ),
    (
        "How many chickens are in the poultry project?",
        "The poultry project has 250 egg-laying chickens.",
        "Kuna kuku wangapi katika mradi wa kuku?",
        "Mradi wa kuku una kuku 250 wanaotaga.",
    ),
    (
        "What crops are grown in the school garden?",
        "The school grows tomatoes, eggplants and spinach in its horticulture project.",
        "Shule inalima mimea gani kwenye bustani?",
        "Shule inalima nyanya, biringanya na mchicha katika mradi wake wa bustani.",
    ),
    (
        "Do students manage the school projects?",
        "Yes. Students from Form 1 to Form 4 choose a project to manage.",
        "Wanafunzi wanasimamia miradi ya shule?",
        "Ndiyo. Wanafunzi wa Form 1 hadi Form 4 huchagua mradi wa kusimamia.",
    ),
    (
        "What happens to the produce from the projects?",
        "Produce such as eggs, tomatoes and tomato paste is sold to the community to sustain the school.",
        "Mazao ya miradi yanatumiwa nini?",
        "Mazao kama mayai, nyanya na pasta ya nyanya huuzwa kwa jamii ili kudumisha shule.",
    ),
    (
        "Does HOCET Secondary School keep dairy cattle?",
        "Yes, dairy cattle are one of the school's agricultural projects.",
        "HOCET Secondary School ina ng'ombe wa maziwa?",
        "Ndiyo, ng'ombe wa maziwa ni moja ya miradi ya kilimo ya shule.",
    ),
    (
        "Does HOCET Secondary School keep pigs?",
        "Yes, pig farming is one of the school's agricultural projects.",
        "HOCET Secondary School inafuga nguruwe?",
        "Ndiyo, ufugaji wa nguruwe ni moja ya miradi ya kilimo ya shule.",
    ),
    (
        "How can I donate to HOCET?",
        "Visit the Donate page on our website or use the payment numbers: Airtel +255 784 396 560, Tigo +255 712 396 560, or M-Pesa +255 673 292 994.",
        "Ninawezaje kuchangia HOCET?",
        "Tembelea ukurasa wa Donate kwenye tovuti yetu au tumia namba za malipo: Airtel +255 784 396 560, Tigo +255 712 396 560, au M-Pesa +255 673 292 994.",
    ),
    (
        "What is the Airtel Money number for donations?",
        "Airtel Money: +255 784 396 560 (Hezekia Mwalugaja).",
        "Namba ya Airtel Money ya michango ni gani?",
        "Airtel Money: +255 784 396 560 (Hezekia Mwalugaja).",
    ),
    (
        "What is the Tigo Pesa number for donations?",
        "YAS/Tigo Pesa: +255 712 396 560 (Hezekia Mwalugaja).",
        "Namba ya Tigo Pesa ya michango ni gani?",
        "YAS/Tigo Pesa: +255 712 396 560 (Hezekia Mwalugaja).",
    ),
    (
        "What is the M-Pesa number for donations?",
        "Vodacom M-Pesa: +255 673 292 994 (HOCET Office).",
        "Namba ya M-Pesa ya michango ni gani?",
        "Vodacom M-Pesa: +255 673 292 994 (Ofisi ya HOCET).",
    ),
    (
        "Can I sponsor a child through HOCET?",
        "Yes. Visit the Donate page on our website to sponsor a child, or contact us for details.",
        "Naweza kudhamini mtoto kupitia HOCET?",
        "Ndiyo. Tembelea ukurasa wa Donate kwenye tovuti yetu ili kudhamini mtoto, au wasiliana nasi kwa maelezo zaidi.",
    ),
    (
        "How can I contact HOCET?",
        "Email info@hocet.or.tz or visit us in Hananasif, Kinondoni, Dar es Salaam, Tanzania.",
        "Ninawezaje kuwasiliana na HOCET?",
        "Tuma barua pepe kwa info@hocet.or.tz au utembelee Hananasif, Kinondoni, Dar es Salaam, Tanzania.",
    ),
    (
        "What is HOCET's email address?",
        "HOCET's email address is info@hocet.or.tz.",
        "Barua pepe ya HOCET ni gani?",
        "Barua pepe ya HOCET ni info@hocet.or.tz.",
    ),
    (
        "Where is Hananasif located?",
        "Hananasif is in Kinondoni, Dar es Salaam, Tanzania.",
        "Hananasif iko wapi?",
        "Hananasif iko Kinondoni, Dar es Salaam, Tanzania.",
    ),
    (
        "What does HOCET do for vulnerable children?",
        "HOCET heals and empowers orphaned and vulnerable children with physical, emotional, spiritual and educational support through its centre and school.",
        "HOCET inawafanyia nini watoto walio katika mazingira hatarishi?",
        "HOCET inaponya na kuwawezesha watoto yatima na walio katika mazingira hatarishi kwa msaada wa kimwili, kihisia, kiroho na kielimu kupitia kituo chake na shule.",
    ),
    (
        "Does HOCET provide accommodation for students?",
        "Yes. HOCET Secondary School is a boarding school and provides accommodation to its students.",
        "HOCET inatoa malazi kwa wanafunzi?",
        "Ndiyo. HOCET Secondary School ni shule ya bweni na hutoa malazi kwa wanafunzi wake.",
    ),
    (
        "Is HOCET registered in Tanzania?",
        "I do not have the registration details in my knowledge base. Please contact info@hocet.or.tz for official documents.",
        "HOCET imesajiliwa nchini Tanzania?",
        "Sina maelezo ya usajili kwenye maarifa yangu. Tafadhali wasiliana na info@hocet.or.tz kwa nyaraka rasmi.",
    ),
    (
        "Can I volunteer at HOCET?",
        "Please contact info@hocet.or.tz for volunteer opportunities.",
        "Naweza kujitolea katika HOCET?",
        "Tafadhali wasiliana na info@hocet.or.tz kwa fursa za kujitolea.",
    ),
    (
        "Does HOCET work with partners?",
        "Yes. HOCET co-founded its school with Kujali International. Contact info@hocet.or.tz for partnership enquiries.",
        "HOCET inafanya kazi na washirika?",
        "Ndiyo. HOCET ilianzisha shule yake kwa ushirikiano na Kujali International. Wasiliana na info@hocet.or.tz kwa masuala ya ushirikiano.",
    ),
    (
        "What is Kujali International?",
        "Kujali International is the partner that co-founded HOCET Secondary School with HOCET in 2007.",
        "Kujali International ni nini?",
        "Kujali International ni shirika washirika ambalo lilianzisha HOCET Secondary School pamoja na HOCET mwaka 2007.",
    ),
    (
        "How many children did HOCET start with?",
        "HOCET started in 2002 as a day center for 30 orphaned children.",
        "HOCET ilianza na watoto wangapi?",
        "HOCET ilianza mwaka 2002 kama kituo cha mchana kwa watoto yatima 30.",
    ),
    (
        "Is HOCET in Tanzania?",
        "Yes. HOCET is in Hananasif, Dar es Salaam, Tanzania.",
        "HOCET iko Tanzania?",
        "Ndiyo. HOCET iko Hananasif, Dar es Salaam, Tanzania.",
    ),
    (
        "Does HOCET help orphans?",
        "Yes. Supporting orphaned and vulnerable children is at the heart of HOCET's mission.",
        "HOCET inasaidia yatima?",
        "Ndiyo. Kusaidia watoto yatima na walio katika mazingira hatarishi ni kiini cha dhamira ya HOCET.",
    ),
    (
        "What values guide the work of HOCET?",
        "HOCET is guided by Community, Hard Work, Sustainability, Accountability, Faith, Good Stewardship and Academic Excellence.",
        "Thamani gani zinaongoza kazi ya HOCET?",
        "HOCET inaongozwa na Jamii, Kazi Ngumu, Uendelevu, Uwajibikaji, Imani, Usimamizi Bora, na Ubora wa Kielimu.",
    ),
    (
        "What is the name of the HOCET school?",
        "The school is called HOCET Secondary School, also known as HSS.",
        "Shule ya HOCET inaitwaje?",
        "Shule inaitwa HOCET Secondary School, inayojulikana pia kama HSS.",
    ),
    (
        "How can I support the school projects?",
        "You can donate through the Donate page or use the payment numbers listed on our website.",
        "Ninawezaje kuunga mkono miradi ya shule?",
        "Unaweza kuchangia kupitia ukurasa wa Donate au kutumia namba za malipo zilizoorodheshwa kwenye tovuti yetu.",
    ),
    (
        "Are donations used to run the school?",
        "Donations support HOCET's work. The school also sells project produce to the community to sustain its activities.",
        "Michango inatumika kuendesha shule?",
        "Michango inasaidia kazi za HOCET. Shule pia huuza mazao ya miradi kwa jamii ili kudumisha shughuli zake.",
    ),
    (
        "Does HOCET offer primary education?",
        "My knowledge base covers HOCET Secondary School (Form 1 to Form 4). Please contact info@hocet.or.tz about other education levels.",
        "HOCET inatoa elimu ya msingi?",
        "Maarifa yangu yanahusu HOCET Secondary School (Form 1 hadi Form 4). Tafadhali wasiliana na info@hocet.or.tz kuhusu viwango vingine vya elimu.",
    ),
    (
        "What is the difference between HOCET and HSS?",
        "HOCET is the parent organisation founded in 2002. HSS is its secondary school, founded in 2007 with Kujali International.",
        "Kuna tofauti gani kati ya HOCET na HSS?",
        "HOCET ni taasisi mama iliyoanzishwa mwaka 2002. HSS ni shule yake ya sekondari, iliyoanzishwa mwaka 2007 na Kujali International.",
    ),
    (
        "How do I reach the HOCET office?",
        "Email info@hocet.or.tz or visit the office in Hananasif, Kinondoni, Dar es Salaam, Tanzania.",
        "Ninawezaje kufikia ofisi ya HOCET?",
        "Tuma barua pepe kwa info@hocet.or.tz au tembelea ofisi iliyo Hananasif, Kinondoni, Dar es Salaam, Tanzania.",
    ),
    (
        "Does HOCET sell eggs or vegetables?",
        "Yes. Produce from the school projects, such as eggs, tomatoes and tomato paste, is sold to the community.",
        "HOCET inauza mayai au mboga?",
        "Ndiyo. Mazao ya miradi ya shule, kama mayai, nyanya na pasta ya nyanya, huuzwa kwa jamii.",
    ),
    (
        "What is the HOCET organisation?",
        "HOCET (Hananasif Orphanage Centre) was founded in 2002 by Hezekia Mwalugaja and is the parent organisation of HOCET Secondary School.",
        "HOCET ni kitu gani?",
        "HOCET (Hananasif Orphanage Centre) ilianzishwa mwaka 2002 na Hezekia Mwalugaja na ni taasisi mama ya HOCET Secondary School.",
    ),
    (
        "Tell me about the school projects",
        "The school runs poultry with 250 egg-laying chickens, horticulture with tomatoes, eggplants and spinach, dairy cattle and pig farming. Students manage the projects and produce is sold to the community.",
        "Nieleeze kuhusu miradi ya shule",
        "Shule ina mradi wa kuku wanaotaga 250, bustani ya nyanya, biringanya na mchicha, ng'ombe wa maziwa na ufugaji wa nguruwe. Wanafunzi wanasimamia miradi na mazao huuzwa kwa jamii.",
    ),
    (
        "When did HOCET start?",
        "HOCET started in 2002 as a day center for 30 orphaned children in Hananasif, Dar es Salaam.",
        "HOCET ilianza lini?",
        "HOCET ilianza mwaka 2002 kama kituo cha mchana kwa watoto yatima 30 huko Hananasif, Dar es Salaam.",
    ),
    (
        "How much does it cost to study at the school?",
        "Secondary education at HOCET Secondary School is free, including accommodation, meals, books and uniforms.",
        "Kusoma shuleni kunagharimu kiasi gani?",
        "Elimu ya sekondari katika HOCET Secondary School ni ya bure, ikijumuisha malazi, chakula, vitabu na sare.",
    ),
    (
        "Where can I donate?",
        "Donate on our website or use Airtel +255 784 396 560, Tigo +255 712 396 560, or M-Pesa +255 673 292 994.",
        "Ninaweza kuchangia wapi?",
        "Changia kupitia tovuti yetu au tumia Airtel +255 784 396 560, Tigo +255 712 396 560, au M-Pesa +255 673 292 994.",
    ),
]


class Command(BaseCommand):
    help = "Seed the chatbot FAQ knowledge base with 55 questions in English and Swahili."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Remove previously seeded FAQs before seeding again.",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            removed = FAQ.all_objects.filter(source=FAQ.Source.SEED).hard_delete()[0]
            self.stdout.write(f"Removed {removed} seeded FAQs.")

        created = 0
        updated = 0
        for english_question, english_answer, swahili_question, swahili_answer in FAQ_DATA:
            pairs = (
                (english_question, english_answer, FAQ.Language.ENGLISH),
                (swahili_question, swahili_answer, FAQ.Language.SWAHILI),
            )
            for question, answer, language in pairs:
                faq = FAQ.objects.filter(question=question, language=language).first()
                if faq:
                    faq.answer = answer
                    faq.source = FAQ.Source.SEED
                    faq.is_active = True
                    faq.save(update_fields=["answer", "source", "is_active", "updated_at"])
                    updated += 1
                else:
                    FAQ.objects.create(
                        question=question,
                        answer=answer,
                        language=language,
                        source=FAQ.Source.SEED,
                    )
                    created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"FAQ knowledge base ready: {created} created, {updated} updated."
            )
        )
        self.stdout.write(
            f"Active FAQs: {FAQ.objects.filter(is_active=True).count()}"
        )
