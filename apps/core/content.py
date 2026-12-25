"""Bilingual content used by HOCET's public pages."""

class Localized:
    """Small helper that renders the right language at template render time."""

    __slots__ = ("sw", "en")

    def __init__(self, sw, en=None):
        self.sw = sw
        self.en = en if en else sw

    def __str__(self):
        return self.en

    def __repr__(self):
        return "Localized(%r, %r)" % (self.sw, self.en)


def t(sw, en=None):
    return Localized(sw, en)


UI = {
    "staff_login": t("Ingia kama Mtumishi", "Staff Login"),
    "login": t("Ingia", "Sign In"),
    "logout": t("Toka", "Sign Out"),
    "username": t("Jina la Mtumiaji", "Username"),
    "password": t("Nenosiri", "Password"),
    "staff_only": t(
        "Eneo hili ni kwa ajili ya watumishi wa HOCET pekee.",
        "This area is reserved for HOCET staff only.",
    ),
    "staff_help": t(
        "Kama huna akaunti au umesahau nenosiri, wasiliana na msimamizi wa mfumo.",
        "If you do not have an account or forgot your password, contact the system administrator.",
    ),
    "back_to_site": t("Rudi kwenye tovuti", "Back to website"),
    "login_heading": t("Karibu tena", "Welcome back"),
    "login_lead": t(
        "Ingiza taarifa zako za akaunti ya mtumishi kuendelea.",
        "Enter your staff account details to continue.",
    ),
    "signed_in_as": t("Umeingia kama", "Signed in as"),
    "quick_actions": t("Vitendo vya Haraka", "Quick Actions"),
    "manage_projects": t("Simamia Miradi", "Manage Projects"),
    "manage_projects_note": t(
        "Ongeza, hariri au sasisha miradi na kiasi kilichopatikana.",
        "Add, edit or update projects and amounts raised.",
    ),
    "contact_messages": t("Ujumbe wa Wadau", "Contact Messages"),
    "contact_messages_note": t(
        "Tazama ujumbe mpya kutoka kwa wadau na wageni.",
        "Review new messages from partners and visitors.",
    ),
    "open_admin": t("Django Admin", "Django Admin"),
    "open_admin_note": t(
        "Simamia watumiaji, maudhui na mipangilio ya mfumo.",
        "Manage users, content and system settings.",
    ),
    "view_website": t("Tazama Tovuti", "View Website"),
    "view_website_note": t(
        "Fungua ukurasa wa mbele wa tovuti ya HOCET.",
        "Open the HOCET public homepage.",
    ),
    "our_projects": t("Miradi Yetu", "Our Projects"),
    "projects_eyebrow": t("Miradi", "Projects"),
    "projects_lead": t(
        "Miradi inayobadilisha maisha ya watoto wetu sasa hivi. Chagua mradi na uchangie leo.",
        "Projects changing the lives of our children right now. Choose a project and give today.",
    ),
    "view_projects": t("Ona Miradi Yote", "View All Projects"),
    "target": t("Lengo", "Target"),
    "raised": t("Zilizopatikana", "Raised"),
    "donate_project": t("Changia Mradi", "Donate"),
    "no_projects": t(
        "Hakuna miradi inayoonyeshwa kwa sasa. Tafadhali angalia tena hivi karibuni.",
        "There are no projects to show right now. Please check back soon.",
    ),
    "founder_eyebrow": t("Neno Kutoka kwa Mwanzilishi", "Word from Founder"),
    "founder_title": t(
        "Kila mtoto ana ndoto. Kazi yetu ni kuhakikisha anapata nafasi ya kuifuatilia.",
        "Every child has a dream. Our work is to make sure they get the chance to pursue it.",
    ),
    "founder_quote": t(
        "We started HOCET with the belief that love and education can change a child's future. Today, we are grateful to everyone who walks this journey with us.",
        "We started HOCET with the belief that love and education can change a child's future. Today, we are grateful to everyone who walks this journey with us.",
    ),
    "founder_role": t(
        "Hezekia Mwalugaja, Founder and Director",
        "Hezekia Mwalugaja, Founder and Director",
    ),
    "founder_cta": t("Soma Historia Yetu", "Read Our Story"),
    "back_to_top": t("Rudi juu", "Back to top"),
    "read_more": t("Soma zaidi", "Read more"),
    "close": t("Funga", "Close"),
    "message_sent": t(
        "Asante! Ujumbe wako umepokelewa. Tutawasiliana nawe hivi karibuni.",
        "Thank you! Your message has been received. We will get back to you soon.",
    ),
    "message_send_failed": t(
        "Samahani, ujumbe wako haukuweza kutumwa. Tafadhali jaribu tena baadaye.",
        "Sorry, your message could not be sent. Please try again later.",
    ),
    "message_form_error": t(
        "Tafadhali sahihisha makosa yaliyo kwenye fomu.",
        "Please correct the errors in the form.",
    ),
    "pledge_sent": t(
        "Asante kwa mchango wako! Tumepokea taarifa zako.",
        "Thank you for your donation! We have received your details.",
    ),
    "send_message": t("Tuma Ujumbe", "Send Message"),
    "back_to_donate": t("Rudi kwenye michango", "Back to donations"),
    "support_project": t("Changia mradi huu", "Support this project"),
    "project_progress": t("Maendeleo ya mchango", "Funding progress"),
    "project_story": t("Kuhusu mradi", "About this project"),
    "pledge_title": t("Fanya Mchango", "Make a Donation"),
    "pledge_lead": t(
        "Chagua kiasi, njia ya malipo na kama unataka kuchangia kila mwezi. Utapewa maelekezo ya kukamilisha malipo.",
        "Choose an amount, a payment method and whether you want to give monthly. You will receive instructions to complete your gift.",
    ),
    "choose_amount": t("Chagua kiasi", "Choose an amount"),
    "custom_amount": t("Au weka kiasi kingine", "Or enter another amount"),
    "pledge_button": t("Thibitisha Mchango", "Submit Donation"),
    "pledge_note": t(
        "Utapewa maelekezo ya malipo papo hapo. Tuma uthibitisho kwa WhatsApp au barua pepe ili tupate kukutumia risiti.",
        "You will receive payment instructions immediately. Send confirmation via WhatsApp or email so we can issue a receipt.",
    ),
    "donation_details": t("Taarifa za Mchango", "Donation Details"),
    "form_error_title": t("Tafadhali rekebisha makosa yafuatayo:", "Please fix the following errors:"),
    "child_before_photo": t("Kabla ya HOCET", "Before HOCET"),
    "child_now_photo": t("Sasa HOCET", "Now at HOCET"),
    "child_dream": t("Ndoto yake", "Their dream"),
    "child_result": t("Matokeo hadi sasa", "Progress so far"),
    "child_history": t("Hadithi yake", "Their story"),
    "full_history": t("Soma historia yote", "Read full story"),
    "pay_now": t("Lipa Sasa", "Pay Now"),
    "pay_now_lead": t(
        "Bonyeza kutuma mchango wako. Utapata namba ya kumbukumbu na maelekezo ya malipo mara moja.",
        "Tap to submit your gift. You will receive a reference and payment instructions immediately.",
    ),
    "payment_method": t("Njia ya Malipo", "Payment Method"),
    "payment_mobile_money_form_note": t(
        "Tuma kiasi kwenye namba ya HOCET ya mtandao uliochagua. Namba zote zipo kwenye sehemu ya njia za malipo hapa chini.",
        "Send your gift to the HOCET number for your chosen network. All numbers are listed in the payment methods section below.",
    ),
    "payment_bank_form_note": t(
        "Weka mchango kwenye akaunti ya HOCET, kisha weka namba ya uthibitisho kama unayo. Maelezo ya benki yapo hapa chini.",
        "Deposit your gift into the HOCET account, then enter the transaction reference if you have one. Bank details are below.",
    ),
    "payment_card_form_note": t(
        "Baada ya kutuma fomu, tutakutumia kiungo salama cha malipo kwa kadi. Hatuombi taarifa za kadi hapa.",
        "After submitting the form, we will send you a secure card payment link. We never ask for card details here.",
    ),
    "payment_paypal_form_note": t(
        "Baada ya kutuma fomu, unaweza kuchangia kupitia PayPal kwenye ukurasa salama. Michango inakubaliwa kwa USD.",
        "After submitting the form, you can give through PayPal on their secure page. Donations are accepted in USD.",
    ),
    "payment_reference": t("Namba ya uthibitisho", "Transaction reference"),
    "payment_reference_help": t(
        "Si lazima. Weka namba uliyopewa na mtandao au benki baada ya kutuma malipo.",
        "Optional. Enter the reference from your mobile network or bank after sending the gift.",
    ),
    "recurring_toggle": t(
        "Nataka kuchangia kila mwezi",
        "I want to give every month",
    ),
    "recurring_toggle_note": t(
        "Mchango wa kudumu unatusaidia kupanga elimu, chakula na huduma za mtoto kwa uhakika. Unaweza kusitisha muda wowote.",
        "Regular giving helps us plan a child's education, food and care reliably. You can stop at any time.",
    ),
    "recurring_interval": t("Mzunguko wa mchango", "Giving frequency"),
    "subscription_pending": t("Inasubiri uanzishaji", "Pending activation"),
    "subscription_active": t("Inaendelea", "Active"),
    "subscription_cancelled_status": t("Imesitishwa", "Cancelled"),
    "subscription_pending_note": t(
        "Tumepokea ombi lako la mchango wa kudumu. Timu yetu itawasiliana nawe ili kuwezesha malipo ya kwanza na usajili wa malipo ya kila mwezi.",
        "We have received your regular giving request. Our team will contact you to set up the first payment and the recurring schedule.",
    ),
    "donation_thanks_eyebrow": t("Asante Kwa Mchango", "Thank You For Giving"),
    "donation_thanks_title": t("Tumepokea taarifa zako", "We have received your details"),
    "donation_thanks_lead": t(
        "Asante kwa kuchagua kusaidia watoto wa HOCET. Hifadhi namba ya kumbukumbu hapa chini kwa mawasiliano yoyote.",
        "Thank you for choosing to support HOCET children. Keep the reference below for any follow-up.",
    ),
    "donation_reference": t("Namba ya kumbukumbu", "Reference"),
    "donation_amount": t("Kiasi", "Amount"),
    "donation_method": t("Njia ya malipo", "Payment method"),
    "donation_status": t("Hali ya mchango", "Donation status"),
    "donation_recurring": t("Mchango wa kudumu", "Recurring gift"),
    "donation_one_time": t("Mchango wa mara moja", "One-time gift"),
    "donation_child": t("Mtoto unayemfadhili", "Child you are sponsoring"),
    "donation_next_steps": t("Hatua zinazofuata", "Next steps"),
    "donation_instruction_mobile": t(
        "Tuma kiasi kwenye namba ya HOCET ya mtandao uliochagua, kisha tutumie uthibitisho wa malipo kwa WhatsApp au barua pepe.",
        "Send the amount to the HOCET number for your chosen network, then share the payment confirmation via WhatsApp or email.",
    ),
    "donation_instruction_bank": t(
        "Weka kiasi kwenye akaunti ya HOCET iliyo hapa chini. Tumia jina lako kama maana ya malipo na tutumie uthibitisho.",
        "Deposit the amount into the HOCET account below. Use your name as the payment reference and send us the confirmation.",
    ),
    "donation_instruction_card": t(
        "Timu yetu itakutumia kiungo salama cha malipo kwa kadi. Usitume taarifa za kadi kwa barua pepe au WhatsApp.",
        "Our team will send you a secure card payment link. Never send card details by email or WhatsApp.",
    ),
    "donation_instruction_paypal": t(
        "Unaweza kuchangia kupitia PayPal kwenye ukurasa salama. Tumia barua pepe ya HOCET iliyo hapa chini.",
        "You can give through PayPal on their secure page. Use the HOCET email below.",
    ),
    "donation_instructions": t("Maelekezo ya malipo", "Payment instructions"),
    "view_payment_methods": t("Ona njia zote za malipo", "View all payment methods"),
    "subscription_management": t("Usimamizi wa ufadhili", "Sponsorship management"),
    "cancel_subscription": t("Sitisha ufadhili", "Stop sponsorship"),
    "cancel_subscription_title": t("Sitisha ufadhili wako?", "Stop your sponsorship?"),
    "cancel_subscription_lead": t(
        "Tunaheshimu uamuzi wako. Ukisitisha, malipo ya kudumu hayatakusanywa tena. Unaweza kuwasiliana nasi kuanzisha tena baadaye.",
        "We respect your decision. If you stop, no further recurring payments will be collected. You can contact us to restart later.",
    ),
    "cancel_subscription_confirm": t(
        "Ndiyo, sitisha ufadhili",
        "Yes, stop my sponsorship",
    ),
    "keep_subscription": t("Hapana, endelea", "No, keep it going"),
    "subscription_cancelled": t(
        "Ufadhili wako umesitishwa. Asante kwa muda uliotumia kusaidia mtoto wa HOCET.",
        "Your sponsorship has been stopped. Thank you for the time you spent supporting a HOCET child.",
    ),
    "subscription_cancelled_title": t("Ufadhili umesitishwa", "Sponsorship stopped"),
    "subscription_cancelled_lead": t(
        "Hakuna malipo mapya ya kudumu yatakayokusanywa. Kama hili si lengo lako, wasiliana nasi ili tuanzishe tena.",
        "No new recurring payments will be collected. If this was not your intention, contact us so we can restart.",
    ),
    "back_home": t("Rudi Nyumbani", "Back Home"),
    "you_are_sponsoring": t("Unamfadhili", "You are sponsoring"),
    "donation_supports_project": t("Mchango huu unasaidia", "This gift supports"),
    "change_project": t("Chagua mradi mwingine", "Choose another project"),
    "sponsorship_form_note": t(
        "Ufadhili wa TZS 50,000 kwa mwezi unajumuisha elimu, chakula, afya na malezi.",
        "A monthly sponsorship of TZS 50,000 covers education, food, health and care.",
    ),
    "what_gift_supports": t("Mchango wako unasaidia nini", "What your gift supports"),
    "gift_education": t("Elimu, vitabu na sare", "Education, books and uniforms"),
    "gift_food": t("Chakula cha lishe na afya", "Nutritious food and health care"),
    "gift_care": t("Malazi salama na malezi", "Safe shelter and care"),
    "secure_giving": t(
        "Taarifa zako zinatumika kwa mawasiliano ya mchango pekee.",
        "Your details are used only to communicate about your donation.",
    ),
    "other_ways": t("Nia njia nyingine za kuchangia?", "Prefer another way to give?"),
    "other_ways_help": t(
        "Tumia mobile money, benki, kadi ya kimataifa au PayPal. Au wasiliana nasi kwa msaada zaidi.",
        "Use mobile money, bank transfer, an international card or PayPal. Or contact us for more help.",
    ),
    "event_steps_title": t("Jinsi ya kupata picha", "How to find photos"),
    "event_step_type": t("Chagua aina ya tukio", "Choose an event type"),
    "event_step_type_note": t(
        "Mahafali, michezo, utamaduni na zaidi.",
        "Graduation, sports, culture and more.",
    ),
    "event_step_year": t("Chagua mwaka", "Choose a year"),
    "event_step_year_note": t(
        "Miaka yote inayopatikana kwa tukio hilo.",
        "Every year available for that event.",
    ),
    "event_step_download": t("Tazama na pakua", "View and download"),
    "event_step_download_note": t(
        "Sogeza picha na upakue unazopenda.",
        "Swipe through and download your favourites.",
    ),
    "event_types_label": t("Aina za Matukio", "Event Types"),
    "event_albums": t("Albamu", "Albums"),
    "event_photos": t("Picha", "Photos"),
    "event_years": t("Miaka", "Years"),
    "event_latest": t("Tukio la hivi karibuni", "Latest event"),
    "event_choose_type": t("Chagua aina ya tukio", "Choose an event type"),
    "event_choose_year": t("Chagua mwaka", "Choose a year"),
    "event_open_album": t("Fungua albamu", "Open album"),
    "event_all_types": t("Aina zote za matukio", "All event types"),
    "event_all_albums": t("Albamu zote", "All albums"),
    "event_more_types": t("Gundua matukio mengine", "Explore more events"),
    "event_back_to_years": t("Rudi kwenye miaka", "Back to years"),
    "event_download": t("Pakua", "Download"),
    "event_download_photo": t("Pakua picha", "Download photo"),
    "event_view_photo": t("Tazama picha", "View photo"),
    "event_swipe_hint": t(
        "Sogeza kushoto au kulia kutazama picha zaidi.",
        "Swipe left or right to see more photos.",
    ),
    "event_previous_photos": t("Picha zilizopita", "Previous photos"),
    "event_next_photos": t("Picha zinazofuata", "Next photos"),
    "event_previous_year": t("Mwaka uliopita", "Previous year"),
    "event_next_year": t("Mwaka unaofuata", "Next year"),
    "event_years_available": t("Miaka inayopatikana", "Available years"),
    "event_download_note": t(
        "Picha zinapakuliwa moja kwa moja kwenye kifaa chako.",
        "Photos download directly to your device.",
    ),
    "event_search_label": t("Tafuta matukio", "Search events"),
    "event_search_placeholder": t(
        "Tafuta aina ya tukio, mfano: Mahafali",
        "Search an event type, e.g. Graduation",
    ),
    "event_search_hint": t(
        "Andika aina ya tukio au mwaka. Matokeo yanaonekana papo hapo.",
        "Type an event type or year. Results appear instantly.",
    ),
    "event_search_clear": t("Futa utafutaji", "Clear search"),
    "event_search_results": t(
        "matokeo ya utafutaji kwa",
        "results for",
    ),
    "event_search_types": t("Aina za matukio", "Event types"),
    "event_search_albums": t("Albamu za matukio", "Event albums"),
    "event_search_no_results": t("Hakuna event hiyo", "No event found"),
    "event_search_no_results_note": t(
        "Hakuna tukio lililopatikana kwa utafutaji huu. Jaribu aina nyingine au mwaka.",
        "No event matches that search. Try another event type or year.",
    ),
    "event_search_show_all": t("Onyesha matukio yote", "Show all events"),
    "choose_payment_method": t("Chagua Njia ya Malipo", "Choose Payment Method"),
    "payment_methods_title": t("Njia za Malipo", "Ways to Give"),
    "payment_methods_lead": t(
        "Unaweza kutuma mchango kwa njia yoyote iliyo hapa chini. Baada ya kutuma, tutumie uthibitisho ili tuweze kukutumia risiti.",
        "You can give through any method below. After sending, share your confirmation so we can issue a receipt.",
    ),
    "mobile_money": t("Mobile Money", "Mobile Money"),
    "mobile_money_lead": t(
        "Tuma kiasi kwenye namba za HOCET kwa mtandao wowote.",
        "Send your gift to HOCET's numbers on any network.",
    ),
    "mobile_money_note": t(
        "Tuma kiasi, kisha tuma uthibitisho kwa WhatsApp au barua pepe.",
        "Send the amount, then share the confirmation via WhatsApp or email.",
    ),
    "bank_transfer": t("Benki", "Bank Transfer"),
    "bank_transfer_lead": t(
        "Weka mchango moja kwa moja kwenye akaunti za HOCET.",
        "Deposit your gift directly into HOCET's bank accounts.",
    ),
    "bank_transfer_note": t(
        "Tafadhali tumia jina la akaunti na namba iliyo hapa chini, kisha tutumie uthibitisho.",
        "Please use the account name and number below, then send us the confirmation.",
    ),
    "account_name": t("Jina la Akaunti", "Account Name"),
    "account_number": t("Namba ya Akaunti", "Account Number"),
    "branch": t("Tawi", "Branch"),
    "international_cards": t("Kadi za Kimataifa", "International Cards"),
    "international_cards_lead": t(
        "Lipa kwa kadi salama kupitia lango letu la malipo.",
        "Pay securely by card through our payment gateway.",
    ),
    "international_cards_note": t(
        "Utapelekwa kwenye lango salama la malipo la Selcom/DPO.",
        "You will be redirected to the secure Selcom/DPO payment gateway.",
    ),
    "pay_with_card": t("Lipa kwa Kadi", "Pay with Card"),
    "paypal": t("PayPal", "PayPal"),
    "paypal_lead": t(
        "Kwa wafadhili wa kimataifa, unaweza kuchangia kupitia PayPal.",
        "International supporters can give securely through PayPal.",
    ),
    "paypal_note": t(
        "Utapelekwa kwenye ukurasa salama wa PayPal. Mchango huu unakubaliwa kwa USD.",
        "You will be taken to PayPal's secure page. Donations are accepted in USD.",
    ),
    "donate_paypal": t("Donate via PayPal", "Donate via PayPal"),
    "send_proof": t("Tuma uthibitisho wa malipo", "Send payment confirmation"),
    "copy": t("Nakili", "Copy"),
    "copied": t("Imenakiliwa", "Copied"),
    "payment_secure": t(
        "Taarifa zako zinatumika kwa mawasiliano ya mchango pekee.",
        "Your details are used only to communicate about your donation.",
    ),
    "general_donation_title": t("Mchango wa jumla", "General donation"),
    "general_donation_note": t(
        "Mchango huu utaelekezwa kwenye mahitaji ya dharura ya HOCET — elimu, chakula, malazi na afya.",
        "This gift will be directed to HOCET's most urgent needs — education, food, shelter and health.",
    ),
    "donation_unavailable": t(
        "Kwa sasa hakuna mradi unaopokea michango. Tafadhali wasiliana nasi.",
        "There is no active project receiving donations right now. Please contact us.",
    ),
    "news": t("Habari", "News"),
    "news_date": t("Tarehe na Mwandishi", "Date and Author"),
    "news_read_more": t("Soma Zaidi", "Read More"),
    "news_written_by": t("Imeandikwa na", "Written by"),
    "news_empty": t(
        "Hakuna habari zilizochapishwa kwa sasa. Tafadhali angalia tena hivi karibuni.",
        "There are no news posts to show right now. Please check back soon.",
    ),
    "news_manage_empty": t(
        "Hakuna habari zilizoongezwa kwa sasa. Anzisha kwa kuongeza habari ya kwanza.",
        "No news has been added yet. Start by adding your first post.",
    ),
    "news_related": t("Habari Nyingine", "Related News"),
    "news_back": t("Rudi kwenye Habari", "Back to News"),
    "manage_news": t("Simamia Habari", "Manage News"),
    "manage_news_note": t(
        "Ongeza, hariri au futa habari na sasisho za HOCET.",
        "Add, edit or delete HOCET news and updates.",
    ),
    "add_news": t("Ongeza Habari", "Add News"),
    "edit_news": t("Hariri Habari", "Edit News"),
    "delete_news": t("Futa Habari", "Delete News"),
    "news_saved": t("Habari imehifadhiwa vizuri.", "News saved successfully."),
    "news_deleted": t("Habari imefutwa vizuri.", "News deleted successfully."),
    "news_delete_confirm": t(
        "Je, una uhakika unataka kufuta habari hii? Kitendo hiki hakiwezi kutenduliwa.",
        "Are you sure you want to delete this news? This action cannot be undone.",
    ),
    "news_published": t("Imechapishwa", "Published"),
    "news_draft": t("Rasimu", "Draft"),
    "news_actions": t("Vitendo", "Actions"),
    "news_edit_action": t("Hariri", "Edit"),
    "news_delete_action": t("Futa", "Delete"),
    "save_changes": t("Hifadhi Mabadiliko", "Save Changes"),
    "cancel_action": t("Ghairi", "Cancel"),
    "support_hocet": t("Changia HOCET", "Support HOCET"),
    "shop": t("Duka", "Shop"),
    "all_products": t("Bidhaa Zote", "All Products"),
    "farm_products": t("Mazao ya Kilimo", "Farm Products"),
    "livestock": t("Mifugo", "Livestock"),
    "merchandise": t("Bidhaa za HOCET", "HOCET Merchandise"),
    "shop_lead": t(
        "Kila ununuzi unaunga mkono elimu, malezi na ustawi wa watoto wa HOCET.",
        "Every purchase supports the education, care and wellbeing of HOCET children.",
    ),
    "buy_product": t("Nunua Sasa", "Buy Now"),
    "ask_about_product": t("Uliza Kuhusu Bidhaa", "Ask About This Product"),
    "home_meta_description": t(
        "HOCET — Hananasif Orphanage Centre. Tunalea, tunaelimisha na kuwapa fursa watoto yatima wa Tanzania.",
        "HOCET — Hananasif Orphanage Centre. We care for, educate and empower orphaned children in Tanzania.",
    ),
    "view_product": t("Ona Bidhaa", "View Product"),
    "order_product": t("Agiza Bidhaa Hii", "Order This Product"),
    "product_about": t("Kuhusu Bidhaa Hii", "About This Product"),
    "product_impact": t("Ununuzi Wako Unasaidiaje", "How Your Purchase Helps"),
    "order_received": t(
        "Asante! Oda yako imepokelewa. Tutawasiliana nawe hivi karibuni.",
        "Thank you! Your order has been received. We will contact you soon.",
    ),
    "checkout": t("Malipo na Oda", "Checkout"),
    "checkout_lead": t(
        "Jaza maelezo yako ya mawasiliano na mahali pa kusafirishia, kisha chagua njia ya malipo.",
        "Fill in your contact and delivery details, then choose how you would like to pay.",
    ),
    "checkout_form_help": t(
        "Staff wa HOCET watahakikisha oda yako kabla ya kuituma.",
        "HOCET staff will review and confirm your order before it is sent.",
    ),
    "checkout_next_step": t(
        "Bonyeza 'Agiza' ili ufungue fomu ya jina, simu, anwani na malipo.",
        "Click 'Order' to open the form for your name, phone, address and payment.",
    ),
    "place_order": t("Wasilisha Oda", "Place Order"),
    "order_received_title": t("Oda yako imepokelewa", "Your order has been received"),
    "order_number": t("Namba ya Oda", "Order Number"),
    "order_review_note": t(
        "Oda yako itathibitishwa na Staff wa HOCET. Tutakutumia ujumbe unapothibitishwa.",
        "Your order will be confirmed by HOCET staff. We will send you a message once it is confirmed.",
    ),
    "continue_shopping": t("Endelea Kununua", "Continue Shopping"),
    "school_projects": t("Miradi ya Shule", "School Projects"),
    "school_projects_lead": t(
        "Miradi inayoendeshwa na wanafunzi wa HOCET Secondary — kilimo, ufugaji na ujuzi wa maisha.",
        "Projects run by HOCET Secondary students — farming, livestock and life skills.",
    ),
    "active": t("Inaendelea", "Active"),
    "suspended": t("Imesitishwa", "Suspended"),
    "view_shop_product": t("Ona Dukani", "View in Shop"),
    "manage_school_projects": t("Simamia Miradi ya Shule", "Manage School Projects"),
    "add_school_project": t("Ongeza Mradi wa Shule", "Add New Project"),
    "edit_school_project": t("Hariri Mradi wa Shule", "Edit School Project"),
    "school_project_saved": t("Mradi wa shule umehifadhiwa vizuri.", "School project saved successfully."),
    "school_project_deleted": t("Mradi wa shule umefutwa vizuri.", "School project deleted successfully."),
    "payment_details": t("Maelezo ya Malipo kwa Simu", "Mobile Money Payment Details"),
    "payment_instruction": t(
        "Tafadhali tuma kiasi husika kisha ututumie uthibitisho (Screenshot) kwa namba hizi.",
        "Please send the amount and then send us the confirmation (screenshot) to these numbers.",
    ),
    "choose_unit": t("Chagua Kipimo", "Choose Unit"),
    "choose_unit_help": t(
        "Chagua kipimo kinachokufaa kabla ya kuweka idadi.",
        "Choose the unit you need before entering the quantity.",
    ),
    "quantity": t("Idadi", "Quantity"),
    "quantity_help": t(
        "Tumia vitufe vya + na - au andika idadi unayotaka.",
        "Use the + and - buttons or type the quantity you need.",
    ),
    "total_price": t("Jumla ya Bei", "Total Price"),
    "price_per_unit": t("Bei kwa kila", "Price per"),
    "delivery_details": t("Maelezo ya Usafirishaji", "Delivery Details"),
    "delivery_address_help": t(
        "Andika Mkoa, Wilaya, Mtaa pamoja na alama maalum.",
        "Include your region, district, street and a nearby landmark.",
    ),
    "payment_instructions": t("Maelekezo ya Malipo", "Payment Instructions"),
    "manage_orders": t("Simamia Oda", "Manage Orders"),
    "manage_orders_note": t(
        "Tazama oda za bidhaa, wateja, anwani na njia za malipo.",
        "Review product orders, customers, addresses and payment methods.",
    ),
    "order_customer": t("Mteja", "Customer"),
    "order_product_col": t("Bidhaa", "Product"),
    "order_delivery": t("Usafirishaji", "Delivery"),
    "order_payment": t("Malipo", "Payment"),
    "our_teachers": t("Walimu Wetu", "Our Teachers"),
    "headquarters": t("Makao Makuu", "Headquarters"),
    "phone_label": t("Simu", "Phone"),
    "email_label": t("Barua pepe", "Email"),
    "explore": t("Chunguza", "Explore"),
    "take_action": t("Fanya Kitu", "Take Action"),
    "full_name": t("Jina Kamili", "Full Name"),
    "role": t("Cheo", "Role"),
    "our_team": t("Timu Yetu", "Our Team"),
    "staff_teachers": t("Watumishi na Walimu", "Staff & Teachers"),
    "team_lead": t(
        "Watu walioko nyuma ya kazi ya kila siku ya HOCET.",
        "The people behind the everyday work at HOCET.",
    ),
    "team_empty": t(
        "Hakuna watumishi waliopo kwa sasa. Tafadhali angalia tena hivi karibuni.",
        "There are no team members to show right now. Please check back soon.",
    ),
    "team_manage_empty": t(
        "Hakuna watumishi waliopo kwenye mfumo. Anzisha kwa kumwongeza wa kwanza.",
        "No team members have been added yet. Start by adding the first one.",
    ),
    "manage_team": t("Simamia Timu", "Manage Team"),
    "manage_team_note": t(
        "Ongeza, hariri au futa watumishi na walimu wanaoonekana kwenye tovuti.",
        "Add, edit or delete the staff and teachers shown on the website.",
    ),
    "add_team_member": t("Ongeza Mtumishi", "Add Team Member"),
    "edit_team_member": t("Hariri Mtumishi", "Edit Team Member"),
    "delete_team_member": t("Futa Mtumishi", "Delete Team Member"),
    "team_saved": t("Taarifa za mtumishi zimehifadhiwa.", "Team member saved successfully."),
    "team_deleted": t("Mtumishi amefutwa vizuri.", "Team member deleted successfully."),
    "team_delete_confirm": t(
        "Je, una uhakika unataka kumfuta mtumishi huyu? Kitendo hiki hakiwezi kutenduliwa.",
        "Are you sure you want to delete this team member? This action cannot be undone.",
    ),
    "add_project": t("Ongeza Mradi", "Add Project"),
    "edit_project": t("Hariri Mradi", "Edit Project"),
    "project_saved": t("Mradi umehifadhiwa vizuri.", "Project saved successfully."),
    "project_deleted": t("Mradi umefutwa vizuri.", "Project deleted successfully."),
    "add_product": t("Ongeza Bidhaa", "Add Product"),
    "edit_product": t("Hariri Bidhaa", "Edit Product"),
    "product_saved": t("Bidhaa imehifadhiwa vizuri.", "Product saved successfully."),
    "product_deleted": t("Bidhaa imefutwa vizuri.", "Product deleted successfully."),
    "add_child": t("Ongeza Mtoto", "Add Child"),
    "edit_child": t("Hariri Mtoto", "Edit Child"),
    "child_saved": t("Taarifa za mtoto zimehifadhiwa.", "Child saved successfully."),
    "child_deleted": t("Taarifa za mtoto zimefutwa vizuri.", "Child deleted successfully."),
    "order_updated": t("Hali ya oda imesasishwa.", "Order status updated."),
    "confirm_delete": t("Thibitisha Kufuta", "Confirm Delete"),
    "delete_note": t(
        "Kipengele hiki kitahamishwa kwenye Pipi (Trash) na kinaweza kurejeshwa.",
        "This item will be moved to the Trash and can be restored later.",
    ),
    "restore": t("Rejesha", "Restore"),
    "page_deleted": t("Ukurasa umefutwa na uko kwenye Pipi.", "Page moved to the Trash."),
    "item_deleted_permanently": t(
        "Kipengele kimefutwa kabisa.", "Item has been permanently deleted."
    ),
    "add_hero": t("Ongeza Picha ya Hero", "Add Hero Slide"),
    "edit_hero": t("Hariri Picha ya Hero", "Edit Hero Slide"),
    "hero_saved": t("Picha ya hero imehifadhiwa.", "Hero slide saved successfully."),
    "hero_deleted": t("Picha ya hero imefutwa.", "Hero slide deleted successfully."),
    "image_help": t(
        "Tafadhali weka picha ya 1920x1080 au 800x600. Ukubwa usizidi 2MB.",
        "Please use a 1920x1080 or 800x600 image. Maximum size 2MB.",
    ),
}


CORE_VALUES = [
    {
        "icon": "users",
        "title": "Community",
        "body": "We welcome children into a vibrant and caring community that provides for their physical, intellectual and spiritual needs.",
    },
    {
        "icon": "briefcase",
        "title": "Hard Work",
        "body": "We embrace personal and community industry as a means of breaking the cycle of poverty.",
    },
    {
        "icon": "chart",
        "title": "Sustainability",
        "body": "Effective solutions must be homegrown -- developed, financed and implemented by Tanzanians.",
    },
    {
        "icon": "shield",
        "title": "Accountability",
        "body": "We maintain an open-door policy with respect to expenditure inquiries and provide detailed financial reports.",
    },
    {
        "icon": "heart",
        "title": "Faith",
        "body": "HOCET was built upon a deep belief in God's promise of redemption for the meek and that to care for orphans is true worship.",
    },
    {
        "icon": "leaf",
        "title": "Good Stewardship",
        "body": "We utilize renewable energies and sustainable agricultural practices to minimize our ecological footprint.",
    },
    {
        "icon": "graduation",
        "title": "Academic Excellence",
        "body": "We challenge students to think critically and explore their natural talents for entrepreneurship.",
    },
]


PAGES = {
    "about": {
        "title": t("Kuhusu HOCET", "About HOCET"),
        "eyebrow": t("Kuhusu Sisi", "About Us"),
        "subtitle": t(
            "Zaidi ya miongo miwili ya malezi, elimu na matumaini kwa watoto wa Tanzania.",
            "More than two decades of care, education and hope for Tanzania's children.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET wakiwa pamoja", "HOCET children together"),
        "intro": {
            "eyebrow": t("Kuhusu HOCET", "About HOCET"),
            "heading": t(
                "Tunaleta mabadiliko kwa upendo, elimu na fursa",
                "Creating change through love, education and opportunity",
            ),
            "paragraphs": [
                t(
                    "HOCET — Hananasif Orphanage Centre — ilianzishwa mwaka 2002 kwa nia ya kuwalea watoto yatima na waliopo hatarini katika mazingira salama, yenye upendo na heshima.",
                    "HOCET — Hananasif Orphanage Centre — was founded in 2002 to raise orphaned and vulnerable children in a safe, loving and respectful environment.",
                ),
                t(
                    "Tulianza kama kituo kidogo cha malezi na kwa miaka tumekua hadi kuanzisha shule inayotoa elimu bure kwa wanafunzi wa Form 1 hadi Form 4. Leo tunaunganisha malezi, elimu, afya na ujuzi wa maisha ili kila mtoto awe na msingi imara.",
                    "We started as a small care centre and over the years grew to establish a school offering free education for Form 1 to Form 4 students. Today we combine care, education, health and life skills so every child has a strong foundation.",
                ),
            ],
            "image": "img/hero/hero-4.jpg",
            "image_alt": t(
                "Wanafunzi wa HOCET wakijifunza darasani",
                "HOCET students learning in class",
            ),
            "caption": t("Elimu bora, malezi yenye upendo.", "Quality education, loving care."),
            "highlights": [
                t("Elimu bure Form 1–4", "Free education Form 1–4"),
                t("Malazi na usalama", "Shelter and safety"),
                t("Afya na lishe bora", "Health and good nutrition"),
                t("Ujuzi wa maisha", "Life skills"),
            ],
        },
        "cards": {
            "eyebrow": t("Tambua HOCET", "Discover HOCET"),
            "heading": t("Jifunze zaidi kuhusu safari yetu", "Learn more about our journey"),
            "lead": t(
                "Historia, dhamira na takwimu zinazoelezea kazi yetu kwa watoto.",
                "History, mission and numbers that tell the story of our work for children.",
            ),
            "items": [
                {
                    "icon": "clock",
                    "title": t("Historia Yetu", "Our History"),
                    "body": t(
                        "Jifunze jinsi HOCET ilivyoanzishwa mwaka 2002 na kukua hadi leo.",
                        "Discover how HOCET was founded in 2002 and has grown ever since.",
                    ),
                    "url": "core:about_history",
                },
                {
                    "icon": "target",
                    "title": t("Dhamira na Maono", "Mission and Vision"),
                    "body": t(
                        "Tazama kile tunachopigania kila siku na maono yetu kwa vizazi vijavyo.",
                        "See what we stand for every day and our vision for the next generation.",
                    ),
                    "url": "core:about_mission",
                },
                {
                    "icon": "chart",
                    "title": t("Takwimu Zetu", "Our Statistics"),
                    "body": t(
                        "Nambari zinazoonyesha kiwango cha huduma tunazotoa kwa watoto.",
                        "The numbers that show the scale of services we provide to children.",
                    ),
                    "url": "core:about_stats",
                },
            ],
        },
        "stats": {
            "eyebrow": t("Takwimu Zetu", "Our Statistics"),
            "heading": t("Matokeo yanayoonekana katika maisha ya watoto", "Results visible in children's lives"),
            "lead": t(
                "Kila namba hapa ni hadithi ya mtoto aliyepata malezi, elimu na nafasi mpya.",
                "Every number here is the story of a child who found care, education and a new chance.",
            ),
            "items": [
                {"value": "20", "suffix": "+", "label": t("Miaka ya Huduma", "Years of Service"), "note": t("Tangu 2002", "Since 2002")},
                {"value": "500", "suffix": "+", "label": t("Watoto Waliotunzwa", "Children Supported"), "note": t("Malazi, elimu na malezi", "Care, education and upbringing")},
                {"value": "4", "suffix": "", "label": t("Madarasa ya Elimu Bure", "Free Education Classes"), "note": t("Form 1 hadi Form 4", "Form 1 to Form 4")},
                {"value": "100", "suffix": "%", "label": t("Dhamira kwa Kila Mtoto", "Dedication to Every Child"), "note": t("Upendo, heshima na fursa", "Love, respect and opportunity")},
            ],
        },
        "values": {
            "eyebrow": t("Maadili ya Msingi", "Core Values"),
            "heading": t("Kanuni zinazotuongoza", "Our Core Values"),
            "items": [
                {"icon": "users", "title": "Community", "body": "HOCET welcomes children into a vibrant and caring community that provides for their physical, intellectual and spiritual needs."},
                {"icon": "briefcase", "title": "Hard Work", "body": "We embrace personal and community industry as a means of breaking the cycle of poverty."},
                {"icon": "chart", "title": "Sustainability", "body": "Effective solutions must be homegrown -- developed, financed and implemented by Tanzanians."},
                {"icon": "shield", "title": "Accountability", "body": "We maintain an open-door policy with respect to expenditure inquiries and provide detailed financial reports."},
                {"icon": "heart", "title": "Faith", "body": "HOCET was built upon a deep belief in God's promise of redemption for the meek and that to care for orphans is true worship."},
                {"icon": "leaf", "title": "Good Stewardship", "body": "We utilize renewable energies and sustainable agricultural practices to minimize our ecological footprint."},
                {"icon": "graduation", "title": "Academic Excellence", "body": "We challenge students to think critically and explore their natural talents for entrepreneurship."},
            ],
        },
        "cta": {
            "title": t("Jiunge nasi kubadilisha maisha", "Join us in changing lives"),
            "body": t(
                "Kuna njia nyingi za kusaidia: kuchangia, kujitolea au kufadhili mtoto. Kila mchango unahesabika.",
                "There are many ways to help: give, volunteer or sponsor a child. Every contribution counts.",
            ),
            "primary_label": t("Changia Sasa", "Donate Now"),
            "primary_url": "core:donate",
            "secondary_label": t("Wasiliana Nasi", "Contact Us"),
            "secondary_url": "core:contact",
        },
    },
    "about/school-history": {
        "title": t("Historia ya Shule", "School History"),
        "eyebrow": t("HOCET Secondary School", "HOCET Secondary School"),
        "parent": t("Kuhusu Sisi", "About Us"),
        "parent_url": "core:about",
        "subtitle": t(
            "Safari ya HOCET Secondary School tangu kuanzishwa mwaka 2007 hadi leo.",
            "The story of HOCET Secondary School, from its founding in 2007 to the learning community it is today.",
        ),
        "image": "img/news/sample-history.jpg",
        "image_alt": t("Historia ya HOCET Secondary School", "HOCET Secondary School history"),
        "intro": {
            "eyebrow": t("Tangu 2007", "Since 2007"),
            "heading": t("Shule iliyojengwa kwa malezi, elimu na matumaini", "Rooted in care since 2007"),
            "paragraphs": [
                t(
                    "HOCET Secondary School ilianza mwaka 2007 kama ahadi ya pamoja kati ya HOCET na Kujali International kuwapa watoto yatima na walio hatarini mahali pa kuishi, kujifunza na kukua kwa heshima.",
                    "HOCET Secondary School began in 2007 as a shared commitment between HOCET and Kujali International to give orphaned and vulnerable children a place to live, learn and grow with dignity.",
                ),
                t(
                    "Kilichoanza kama jamii ndogo ya shule kimekua kuwa shule ya sekondari yenye madarasa, mabweni, chakula, ushauri na miradi ya vitendo. Kila sehemu ya shule imejengwa juu ya wazo moja: mtoto anayejaliwa anaweza kujifunza, na anayejifunza anaweza kujenga maisha yake.",
                    "What started as a small school community has grown into a full secondary school with classrooms, boarding, meals, guidance and practical projects. Every part of the school is designed around one idea: a child who is cared for can learn, and a child who learns can build an independent future.",
                ),
            ],
        },
        "facts": [
            {"label": t("Ilianzishwa", "Founded"), "value": t("2007", "2007")},
            {"label": t("Usajili", "Registration"), "value": t("S5068", "S5068")},
            {"label": t("Kituo cha NECTA", "NECTA Centre"), "value": t("S5661", "S5661")},
            {"label": t("Mahali", "Location"), "value": t("Shungubweni, Dar es Salaam", "Shungubweni, Dar es Salaam")},
        ],
        "milestones": {
            "eyebrow": t("Safari Yetu", "Our Journey"),
            "heading": t("Hatua muhimu kwa miaka", "Milestones through the years"),
        },
        "cta": {
            "heading": t("Kuwa sehemu ya sura inayofuata", "Be part of the next chapter"),
            "body": t("Msaada wako unasaidia HOCET kuendelea kutoa elimu, malezi na fursa kwa watoto wanaohitaji zaidi.", "Your support helps HOCET continue providing education, care and opportunity to children who need it most."),
            "primary_label": t("Changia Sasa", "Donate Now"),
            "secondary_label": t("Tembelea Shule Yetu", "Visit Our School"),
        },
        "sections": [],
    },
    "about/historia": {
        "title": t("Historia Yetu", "Our History"),
        "eyebrow": t("Kuhusu Sisi", "About Us"),
        "parent": t("Kuhusu Sisi", "About Us"),
        "parent_url": "core:about",
        "subtitle": t(
            "Safari ya HOCET kutoka kituo kidogo cha malezi hadi kituo kinachotoa elimu bure.",
            "HOCET's journey from a small care centre to a centre offering free education.",
        ),
        "image": "img/hero/hero-4.jpg",
        "image_alt": t("Wanafunzi wa HOCET darasani", "HOCET students in class"),
        "intro": {
            "eyebrow": t("Tangu 2002", "Since 2002"),
            "heading": t("Tulianza kwa watoto wachache, tukaweka msingi wa matumaini", "We started with a few children and built a foundation of hope"),
            "paragraphs": [
                t(
                    "Moved by the needs of one recently-orphaned girl at his church, Hezekia Mwalugaja took her in, and by 2002, thirty orphaned children were living in his home. This marked the founding of Hananasif Orphanage Center (HOCET), a day center in Dar es Salaam to provide meals, medical care, after-school tutoring, and counseling.",
                    "Moved by the needs of one recently-orphaned girl at his church, Hezekia Mwalugaja took her in, and by 2002, thirty orphaned children were living in his home. This marked the founding of Hananasif Orphanage Center (HOCET), a day center in Dar es Salaam to provide meals, medical care, after-school tutoring, and counseling.",
                ),
                t(
                    "Hezekia recognized that addressing only basic needs (food, clothing, shelter) was not enough. He envisioned a new direction: transforming orphanages into faith and community projects that provide top-quality education, primary healthcare, mental health support, and entrepreneurship training.",
                    "Hezekia recognized that addressing only basic needs (food, clothing, shelter) was not enough. He envisioned a new direction: transforming orphanages into faith and community projects that provide top-quality education, primary healthcare, mental health support, and entrepreneurship training.",
                ),
            ],
            "image": "img/hero/hero-1.jpg",
            "image_alt": t("Watoto wakicheka pamoja", "Children laughing together"),
            "caption": t("Tangu 2002 hadi leo.", "From 2002 to today."),
            "highlights": [
                t("2002: HOCET ilianzishwa", "2002: HOCET was founded"),
                t("Elimu bure Form 1–4", "Free education Form 1–4"),
                t("Huduma za afya na lishe", "Health and nutrition services"),
                t("Ujuzi kwa vijana", "Skills for young people"),
            ],
        },
        "timeline": {
            "eyebrow": t("Hatua Muhimu", "Key Milestones"),
            "heading": t("Matukio yaliyojenga HOCET", "Milestones that built HOCET"),
            "items": [
                {"year": "2002", "title": t("Kuanzishwa kwa HOCET", "HOCET is founded"), "body": t("Tulianza kama kituo kidogo cha malezi kwa watoto yatima na waliopo hatarini.", "We started as a small care centre for orphaned and vulnerable children.")},
                {"year": "2006", "title": t("Upanuzi wa malezi", "Care expands"), "body": t("Tuliongeza nafasi za malazi na huduma za msingi kwa watoto zaidi.", "We expanded accommodation and basic services for more children.")},
                {"year": "2007", "title": t("Tulianzisha shule yetu ya sekondari", "Established our secondary school"), "body": t("HOCET Secondary School ilianzishwa kwa ushirikiano na Kujali International mwaka 2007 ili kutoa elimu bora kwa vijana yatima na waliopo hatarini.", "HOCET Secondary School was co-founded with Kujali International in 2007 to provide quality education to orphaned and vulnerable youth.")},
                {"year": "2018", "title": t("Afya na lishe", "Health and nutrition"), "body": t("Tukaweka mfumo wa ufuatiliaji wa afya, lishe na ustawi wa mtoto.", "We put in place a system for monitoring children's health, nutrition and wellbeing.")},
                {"year": "2024", "title": t("Ujuzi na uwezeshaji", "Skills and empowerment"), "body": t("Tukaongeza mafunzo ya ujuzi wa maisha, uongozi na mwongozo wa kazi.", "We added life skills, leadership and career guidance training.")},
            ],
        },
        "stats": {
            "eyebrow": t("Takwimu Zetu", "Our Statistics"),
            "heading": t("Zaidi ya miongo miwili ya huduma", "More than two decades of service"),
            "items": [
                {"value": "20", "suffix": "+", "label": t("Miaka ya Huduma", "Years of Service"), "note": t("Tangu 2002", "Since 2002")},
                {"value": "500", "suffix": "+", "label": t("Watoto Waliotunzwa", "Children Supported"), "note": t("Malazi, elimu na malezi", "Care, education and upbringing")},
                {"value": "4", "suffix": "", "label": t("Madarasa ya Elimu Bure", "Free Education Classes"), "note": t("Form 1 hadi Form 4", "Form 1 to Form 4")},
                {"value": "100", "suffix": "%", "label": t("Dhamira kwa Kila Mtoto", "Dedication to Every Child"), "note": t("Upendo, heshima na fursa", "Love, respect and opportunity")},
            ],
        },
        "cta": {
            "title": t("Historia inaendelea", "The story continues"),
            "body": t("Mchango wako unaandika sura mpya ya matumaini kwa mtoto wa HOCET.", "Your gift writes a new chapter of hope for an HOCET child."),
            "primary_label": t("Changia Sasa", "Donate Now"),
            "primary_url": "core:donate",
            "secondary_label": t("Wasiliana Nasi", "Contact Us"),
            "secondary_url": "core:contact",
        },
    },
    "about/dhamira-na-maono": {
        "title": t("Dhamira na Maono", "Mission and Vision"),
        "eyebrow": t("Kuhusu Sisi", "About Us"),
        "parent": t("Kuhusu Sisi", "About Us"),
        "parent_url": "core:about",
        "subtitle": t(
            "Kile tunachopigania kila siku na mustakabali tunaoutakia kila mtoto.",
            "What we stand for every day and the future we want for every child.",
        ),
        "image": "img/hero/hero-3.jpg",
        "image_alt": t("Watoto wa HOCET wakiwa na furaha", "Happy HOCET children"),
        "intro": {
            "eyebrow": t("Kuhusu Sisi", "About Us"),
            "heading": t("Upendo ndio msingi wa kila tunachofanya", "Love is the foundation of everything we do"),
            "paragraphs": [
                t(
                    "HOCET inaamini kwamba kila mtoto ana thamani na ana haki ya kupata malezi, elimu na fursa ya kukua kikamilifu.",
                    "HOCET believes that every child has value and the right to care, education and the opportunity to grow fully.",
                ),
                t(
                    "Dhamira na maono yetu yanaongoza maamuzi yetu ya kila siku, kuanzia darasani hadi nyumbani.",
                    "Our mission and vision guide our daily decisions, from the classroom to the home.",
                ),
            ],
            "image": "img/hero/hero-2.jpg",
            "image_alt": t("Tabasamu za watoto wa HOCET", "Smiles of HOCET children"),
            "caption": t("Tunajenga msingi imara kwa kila mtoto.", "Building a strong foundation for every child."),
            "highlights": [
                t("Upendo", "Love"),
                t("Heshima", "Respect"),
                t("Elimu", "Education"),
                t("Uwazi", "Transparency"),
            ],
        },
        "cards": {
            "eyebrow": t("Mwelekeo Wetu", "Our Direction"),
            "heading": t("Dhamira Yetu na Maono Yetu", "Our Mission and Vision"),
            "lead": t(
                "Tunaunganisha maadili na vitendo ili kuwapa watoto maisha yenye matumaini.",
                "We connect values and action to give children lives full of hope.",
            ),
            "items": [
                {
                    "icon": "target",
                    "title": t("Dhamira Yetu", "Our Mission"),
                    "body": t(
                        "To heal the broken minds and hearts of Tanzania's orphaned and vulnerable children and empower them with the physical, emotional, spiritual and educational tools to overcome their situation.",
                        "To heal the broken minds and hearts of Tanzania's orphaned and vulnerable children and empower them with the physical, emotional, spiritual and educational tools to overcome their situation.",
                    ),
                },
                {
                    "icon": "eye",
                    "title": t("Maono Yetu", "Our Vision"),
                    "body": t(
                        "A Tanzania where orphaned and vulnerable youth have access to a world-class education, entrepreneurial leadership training, and a safe, caring, and enriching learning community.",
                        "A Tanzania where orphaned and vulnerable youth have access to a world-class education, entrepreneurial leadership training, and a safe, caring, and enriching learning community.",
                    ),
                },
            ],
        },
        "values": {
            "eyebrow": t("Maadili Yetu", "Our Values"),
            "heading": t("Kanuni zinazotuongoza", "Principles that guide us"),
            "items": [
                {"icon": "users", "title": "Community", "body": "HOCET welcomes children into a vibrant and caring community that provides for their physical, intellectual and spiritual needs."},
                {"icon": "briefcase", "title": "Hard Work", "body": "We embrace personal and community industry as a means of breaking the cycle of poverty."},
                {"icon": "chart", "title": "Sustainability", "body": "Effective solutions must be homegrown -- developed, financed and implemented by Tanzanians."},
                {"icon": "shield", "title": "Accountability", "body": "We maintain an open-door policy with respect to expenditure inquiries and provide detailed financial reports."},
                {"icon": "heart", "title": "Faith", "body": "HOCET was built upon a deep belief in God's promise of redemption for the meek and that to care for orphans is true worship."},
                {"icon": "leaf", "title": "Good Stewardship", "body": "We utilize renewable energies and sustainable agricultural practices to minimize our ecological footprint."},
                {"icon": "graduation", "title": "Academic Excellence", "body": "We challenge students to think critically and explore their natural talents for entrepreneurship."},
            ],
        },
        "cta": {
            "title": t("Tusaidie kutimiza dhamira hii", "Help us fulfil this mission"),
            "body": t("Kila mchango unatuwezesha kuendelea kuwapa watoto malezi na elimu bora.", "Every gift enables us to keep providing children with quality care and education."),
            "primary_label": t("Changia Sasa", "Donate Now"),
            "primary_url": "core:donate",
            "secondary_label": t("Kujitolea", "Volunteer"),
            "secondary_url": "core:volunteer",
        },
    },
    "about/takwimu": {
        "title": t("Takwimu Zetu", "Our Statistics"),
        "eyebrow": t("Kuhusu Sisi", "About Us"),
        "parent": t("Kuhusu Sisi", "About Us"),
        "parent_url": "core:about",
        "subtitle": t(
            "Nambari zinazoonyesha kiwango cha huduma tunazotoa kwa watoto wa HOCET.",
            "The numbers that show the scale of services we provide to HOCET children.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
        "intro": {
            "eyebrow": t("Uwazi wa Takwimu", "Transparent Numbers"),
            "heading": t("Tunapima ili kuboresha kila siku", "We measure so we can improve every day"),
            "paragraphs": [
                t(
                    "HOCET inafuatilia maendeleo ya watoto kupitia takwimu za mahudhurio, afya, lishe na maendeleo ya kitaaluma.",
                    "HOCET tracks children's progress through attendance, health, nutrition and academic performance data.",
                ),
                t(
                    "Takwimu hizi zinatusaidia kuchukua maamuzi sahihi na kuwasilisha kwa uwazi kwa wadau wetu.",
                    "This data helps us make sound decisions and report transparently to our partners.",
                ),
            ],
            "image": "img/hero/hero-4.jpg",
            "image_alt": t("Mwalimu akiwa na wanafunzi", "A teacher with students"),
            "caption": t("Kila namba ni mtoto.", "Every number is a child."),
            "highlights": [
                t("Mahudhurio shuleni", "School attendance"),
                t("Afya na lishe", "Health and nutrition"),
                t("Maendeleo ya kitaaluma", "Academic progress"),
                t("Ustawi wa mtoto", "Child wellbeing"),
            ],
        },
        "stats": {
            "eyebrow": t("Takwimu za HOCET", "HOCET in Numbers"),
            "heading": t("Matokeo yanayoonekana katika maisha ya watoto", "Results visible in children's lives"),
            "lead": t(
                "Tunajivunia kila hatua tunayopiga pamoja na watoto wetu.",
                "We are proud of every step we take together with our children.",
            ),
            "items": [
                {"value": "20", "suffix": "+", "label": t("Miaka ya Huduma", "Years of Service"), "note": t("Tangu 2002", "Since 2002")},
                {"value": "500", "suffix": "+", "label": t("Watoto Waliotunzwa", "Children Supported"), "note": t("Malazi, elimu na malezi", "Care, education and upbringing")},
                {"value": "4", "suffix": "", "label": t("Madarasa ya Elimu Bure", "Free Education Classes"), "note": t("Form 1 hadi Form 4", "Form 1 to Form 4")},
                {"value": "100", "suffix": "%", "label": t("Dhamira kwa Kila Mtoto", "Dedication to Every Child"), "note": t("Upendo, heshima na fursa", "Love, respect and opportunity")},
            ],
        },
        "cards": {
            "eyebrow": t("Tunapima Nini", "What We Measure"),
            "heading": t("Viashiria vinavyotuongoza", "Indicators that guide us"),
            "lead": t(
                "Tunazingatia ustawi wa mtoto kwa ujumla, si darasa pekee.",
                "We focus on the whole child's wellbeing, not only the classroom.",
            ),
            "items": [
                {"icon": "book", "title": t("Elimu", "Education"), "body": t("Mahudhurio, maendeleo na mafanikio ya wanafunzi darasani.", "Attendance, progress and student achievement in class.")},
                {"icon": "heart", "title": t("Afya", "Health"), "body": t("Ufuatiliaji wa afya, chanjo na upatikanaji wa huduma za matibabu.", "Health monitoring, vaccinations and access to medical services.")},
                {"icon": "home", "title": t("Malezi", "Care"), "body": t("Usalama wa nyumbani, lishe na ustawi wa kihisia wa mtoto.", "A safe home, nutrition and the emotional wellbeing of each child.")},
            ],
        },
        "cta": {
            "title": t("Saidia kuongeza takwimu hizi", "Help these numbers grow"),
            "body": t("Mchango wako unagusa maisha ya mtoto mmoja kwa wakati mmoja.", "Your support touches the life of one child at a time."),
            "primary_label": t("Changia Sasa", "Donate Now"),
            "primary_url": "core:donate",
            "secondary_label": t("Soma Historia Yetu", "Read Our History"),
            "secondary_url": "core:about_history",
        },
    },
    "programs": {
        "title": t("Programu Zetu", "Our Programs"),
        "eyebrow": t("Programu na Miradi", "Programs and Projects"),
        "subtitle": t(
            "Mchanganyiko wa elimu, malezi, afya na ujuzi unaomjenga mtoto mzima.",
            "A combination of education, care, health and skills that builds the whole child.",
        ),
        "image": "img/hero/hero-4.jpg",
        "image_alt": t("Wanafunzi wa HOCET", "HOCET students"),
        "intro": {
            "eyebrow": t("Programu Zetu", "Our Programs"),
            "heading": t("Kila mtoto anapata fursa ya kukua kikamilifu", "Every child gets the chance to grow fully"),
            "paragraphs": [
                t(
                    "Programu zetu zinaunganisha elimu, malezi, afya na ujuzi ili kumjenga mtoto mzima — si darasani pekee, bali katika maisha yote.",
                    "Our programs combine education, care, health and skills to build the whole child — not only in the classroom, but in all of life.",
                ),
                t(
                    "Kila programu ina malengo yanayopimika na inafuatiliwa kwa karibu ili kuhakikisha mtoto anapata msaada unaomfaa.",
                    "Each program has measurable goals and is closely monitored to ensure each child receives the right support.",
                ),
            ],
            "image": "img/hero/hero-2.jpg",
            "image_alt": t("Watoto wa HOCET wakiwa na furaha", "Happy HOCET children"),
            "caption": t("Malezi, elimu na fursa kwa kila mtoto.", "Care, education and opportunity for every child."),
            "highlights": [
                t("Elimu Bure", "Free Education"),
                t("Malezi na Hifadhi", "Care and Shelter"),
                t("Afya na Lishe", "Health and Nutrition"),
                t("Ujuzi na Uwezeshaji", "Skills and Empowerment"),
            ],
        },
        "cards": {
            "eyebrow": t("Programu Zetu", "Our Programs"),
            "heading": t("Chagua programu unayotaka kuijua", "Choose a program to explore"),
            "lead": t(
                "Kila programa ina maelezo kamili, malengo na njia za kusaidia.",
                "Each program has full details, goals and ways to help.",
            ),
            "items": [
                {"icon": "graduation", "title": t("Elimu Bure", "Free Education"), "body": t("Dawati, sare, vitabu na walimu bora kwa wanafunzi wa sekondari bila ada yoyote.", "Desks, uniforms, books and quality teachers for secondary students without any fees."), "url": "core:program_education"},
                {"icon": "home", "title": t("Malezi na Hifadhi", "Care and Shelter"), "body": t("Nyumba salama, chakula cha lishe na malezi yenye upendo kwa kila mtoto.", "A safe home, nutritious food and loving care for every child."), "url": "core:program_care"},
                {"icon": "health", "title": t("Afya na Lishe", "Health and Nutrition"), "body": t("Ufuatiliaji wa afya, chanjo, usafi na milo yenye lishe kwa ukuaji bora.", "Health monitoring, vaccinations, hygiene and nutritious meals for healthy growth."), "url": "core:program_health"},
                {"icon": "lightbulb", "title": t("Ujuzi na Uwezeshaji", "Skills and Empowerment"), "body": t("Mafunzo ya ujuzi wa maisha, uongozi na mwongozo wa kazi kwa vijana.", "Life skills, leadership and career guidance training for young people."), "url": "core:program_skills"},
            ],
        },
        "cta": {
            "title": t("Saidia programu inayokugusa", "Support a program that speaks to you"),
            "body": t("Unaweza kuchangia programu yoyote au kuwasiliana nasi kwa msaada zaidi.", "You can give to any program or contact us for more information."),
            "primary_label": t("Changia Sasa", "Donate Now"),
            "primary_url": "core:donate",
            "secondary_label": t("Wasiliana Nasi", "Contact Us"),
            "secondary_url": "core:contact",
        },
    },
    "programs/elimu-bure": {
        "title": t("Elimu Bure", "Free Education"),
        "eyebrow": t("Programu Zetu", "Our Programs"),
        "parent": t("Programu Zetu", "Our Programs"),
        "parent_url": "core:programs",
        "subtitle": t(
            "Elimu ya sekondari bila ada kwa Form 1 hadi Form 4, ikiwa na walimu bora na mazingira salama.",
            "Free secondary education from Form 1 to Form 4, with quality teachers and a safe environment.",
        ),
        "image": "img/hero/hero-4.jpg",
        "image_alt": t("Wanafunzi wa HOCET darasani", "HOCET students in class"),
        "intro": {
            "eyebrow": t("Elimu Bure", "Free Education"),
            "heading": t("Elimu bora isiyomhitaji mzazi kulipa ada", "Quality education without fees for parents"),
            "paragraphs": [
                t(
                    "Shule yetu inatoa elimu bure kwa wanafunzi wa Form 1 hadi Form 4. Tunatoa dawati, sare, vitabu na vifaa vya kujifunzia ili masomo yasiwe kikwazo.",
                    "Our school offers free education for Form 1 to Form 4 students. We provide desks, uniforms, books and learning materials so that costs are not a barrier.",
                ),
                t(
                    "Walimu wetu wanafuatilia maendeleo ya kila mwanafunzi na kutoa msaada wa ziada pale inapohitajika. Lengo ni kila mtoto kumaliza sekondari akiwa na msingi imara.",
                    "Our teachers monitor each student's progress and provide extra support when needed. The goal is for every child to complete secondary school with a strong foundation.",
                ),
            ],
            "image": "img/hero/hero-1.jpg",
            "image_alt": t("Wanafunzi wakiwa pamoja shuleni", "Students together at school"),
            "caption": t("Elimu ni ufunguo wa mustakabali bora.", "Education is the key to a better future."),
            "highlights": [
                t("Ada ya sifuri", "Zero school fees"),
                t("Sare, vitabu na dawati", "Uniforms, books and desks"),
                t("Walimu wa kujitolea", "Dedicated teachers"),
                t("Msaada wa ziada", "Extra learning support"),
            ],
        },
        "cards": {
            "eyebrow": t("Kile Tunachotoa", "What We Provide"),
            "heading": t("Mazingira bora ya kujifunza", "A better learning environment"),
            "lead": t(
                "Tunahakikisha kila mwanafunzi anapata vifaa na msaada unaohitajika ili kufanikisha masomo.",
                "We make sure every student gets the materials and support needed to succeed.",
            ),
            "items": [
                {"icon": "book", "title": t("Vitabu na Vifaa", "Books and Materials"), "body": t("Vitabu vya kiada, madaftari na vifaa vya maabara kwa kila mwanafunzi.", "Textbooks, notebooks and laboratory materials for every student.")},
                {"icon": "users", "title": t("Walimu Bora", "Quality Teachers"), "body": t("Walimu wenye ujuzi na moyo wa kuwasaidia wanafunzi kufanikiwa.", "Skilled teachers with a heart for helping students succeed.")},
                {"icon": "graduation", "title": t("Mafanikio ya Kitaaluma", "Academic Success"), "body": t("Ufuatiliaji wa maendeleo na msaada wa ziada kwa wanafunzi wanaohitaji.", "Progress tracking and extra support for students who need it.")},
            ],
        },
        "stats": {
            "eyebrow": t("Elimu kwa Nambari", "Education in Numbers"),
            "heading": t("Tunawekeza kwenye kila darasa", "Investing in every classroom"),
            "items": [
                {"value": "4", "suffix": "", "label": t("Madarasa", "Classes"), "note": t("Form 1 hadi Form 4", "Form 1 to Form 4")},
                {"value": "0", "suffix": "", "label": t("Ada za Shule", "School Fees"), "note": t("Elimu bure kwa wote", "Free for all")},
                {"value": "100", "suffix": "%", "label": t("Dhamira", "Dedication"), "note": t("Kwa kila mwanafunzi", "To every student")},
            ],
        },
        "cta": {
            "title": t("Saidia elimu ya mtoto", "Support a child's education"),
            "body": t("Mchango wako unalipa vitabu, sare, dawati na msaada wa ziada.", "Your gift pays for books, uniforms, desks and extra support."),
            "primary_label": t("Changia Elimu", "Support Education"),
            "primary_url": "core:donate",
            "secondary_label": t("Zungumza Nasi", "Talk to Us"),
            "secondary_url": "core:contact",
        },
    },
    "programs/malezi-na-hifadhi": {
        "title": t("Malezi na Hifadhi", "Care and Shelter"),
        "eyebrow": t("Programu Zetu", "Our Programs"),
        "parent": t("Programu Zetu", "Our Programs"),
        "parent_url": "core:programs",
        "subtitle": t(
            "Nyumba salama, chakula cha lishe na malezi yenye upendo kwa kila mtoto chipukizi.",
            "A safe home, nutritious food and loving care for every growing child.",
        ),
        "image": "img/hero/hero-3.jpg",
        "image_alt": t("Watoto wakicheka pamoja", "Children laughing together"),
        "intro": {
            "eyebrow": t("Malezi na Hifadhi", "Care and Shelter"),
            "heading": t("Nyumbani ni mahali penye upendo na usalama", "Home is a place of love and safety"),
            "paragraphs": [
                t(
                    "HOCET inawapa watoto nyumba salama, chakula cha lishe na mazingira ya kukua kwa amani. Tunazingatia ustawi wa kila mtoto kwa mwili, akili na moyo.",
                    "HOCET gives children a safe home, nutritious food and a peaceful environment to grow. We consider each child's physical, mental and emotional wellbeing.",
                ),
                t(
                    "Walezi wetu wanajenga mahusiano ya kuaminiana na kila mtoto, wakihakikisha sauti yake inasikika na mahitaji yake yanatimizwa.",
                    "Our caregivers build trusting relationships with each child, ensuring their voice is heard and their needs are met.",
                ),
            ],
            "image": "img/hero/hero-1.jpg",
            "image_alt": t("Watoto wa HOCET wakiwa nje", "HOCET children outside"),
            "caption": t("Kila mtoto anastahili nyumba yenye upendo.", "Every child deserves a loving home."),
            "highlights": [
                t("Nyumba salama", "Safe accommodation"),
                t("Chakula cha lishe", "Nutritious food"),
                t("Walezi wenye upendo", "Caring house parents"),
                t("Usalama wa kihisia", "Emotional safety"),
            ],
        },
        "cards": {
            "eyebrow": t("Kile Tunachotoa", "What We Provide"),
            "heading": t("Malezi yanayomjenga mtoto mzima", "Care that builds the whole child"),
            "lead": t(
                "Tunajenga mazingira ambayo yanamfanya mtoto ajisikie kuwa sehemu ya familia.",
                "We create an environment where every child feels part of a family.",
            ),
            "items": [
                {"icon": "home", "title": t("Malazi Salama", "Safe Shelter"), "body": t("Vyumba safi, usalama wa kila siku na mazingira ya kujisikia nyumbani.", "Clean rooms, daily safety and an environment that feels like home.")},
                {"icon": "heart", "title": t("Lishe Bora", "Good Nutrition"), "body": t("Milo mitatu yenye lishe kila siku kwa ukuaji na afya bora.", "Three nutritious meals every day for growth and good health.")},
                {"icon": "users", "title": t("Malezi ya Familia", "Family Care"), "body": t("Walezi wanaojenga mahusiano ya upendo, heshima na uaminifu.", "Caregivers who build relationships of love, respect and trust.")},
            ],
        },
        "stats": {
            "eyebrow": t("Malezi kwa Nambari", "Care in Numbers"),
            "heading": t("Nyumba moja, ndoto nyingi", "One home, many dreams"),
            "items": [
                {"value": "500", "suffix": "+", "label": t("Watoto Waliotunzwa", "Children Supported"), "note": t("Tangu 2002", "Since 2002")},
                {"value": "3", "suffix": "", "label": t("Milo kwa Siku", "Meals per Day"), "note": t("Lishe bora", "Good nutrition")},
                {"value": "100", "suffix": "%", "label": t("Usalama", "Safety"), "note": t("Mazingira ya upendo", "A loving environment")},
            ],
        },
        "cta": {
            "title": t("Saidia nyumba ya mtoto", "Support a child's home"),
            "body": t("Mchango wako unaleta chakula, malazi na malezi yenye upendo.", "Your gift brings food, shelter and loving care."),
            "primary_label": t("Changia Malezi", "Support Care"),
            "primary_url": "core:donate",
            "secondary_label": t("Wasiliana Nasi", "Contact Us"),
            "secondary_url": "core:contact",
        },
    },
    "programs/afya-na-lishe": {
        "title": t("Afya na Lishe", "Health and Nutrition"),
        "eyebrow": t("Programu Zetu", "Our Programs"),
        "parent": t("Programu Zetu", "Our Programs"),
        "parent_url": "core:programs",
        "subtitle": t(
            "Ufuatiliaji wa afya, chanjo, usafi na milo yenye lishe kwa ukuaji bora wa mtoto.",
            "Health monitoring, vaccinations, hygiene and nutritious meals for healthy child development.",
        ),
        "image": "img/hero/hero-2.jpg",
        "image_alt": t("Watoto wa HOCET wakiwa na afya", "Healthy HOCET children"),
        "intro": {
            "eyebrow": t("Afya na Lishe", "Health and Nutrition"),
            "heading": t("Afya bora ni msingi wa kujifunza na kukua", "Good health is the foundation for learning and growth"),
            "paragraphs": [
                t(
                    "Tunafuatilia afya ya kila mtoto kwa karibu kupitia ukaguzi wa mara kwa mara, chanjo na ushirikiano na wataalamu wa afya.",
                    "We closely monitor each child's health through regular check-ups, vaccinations and collaboration with health professionals.",
                ),
                t(
                    "Milo yenye lishe, usafi wa mazingira na msaada wa kisaikolojia vinahakikisha mtoto anakuwa vizuri na anajifunza kwa ufanisi.",
                    "Nutritious meals, environmental hygiene and psychosocial support ensure children are well and can learn effectively.",
                ),
            ],
            "image": "img/hero/hero-3.jpg",
            "image_alt": t("Tabasamu za watoto", "Children's smiles"),
            "caption": t("Afya ni uwekezaji kwa kila mtoto.", "Health is an investment in every child."),
            "highlights": [
                t("Ukaguzi wa afya", "Health check-ups"),
                t("Chanjo kwa wakati", "Timely vaccinations"),
                t("Milo yenye lishe", "Nutritious meals"),
                t("Msaada wa kisaikolojia", "Psychosocial support"),
            ],
        },
        "cards": {
            "eyebrow": t("Kile Tunachotoa", "What We Provide"),
            "heading": t("Huduma zinazomlinda mtoto", "Services that protect the child"),
            "lead": t(
                "Tunazingatia afya ya mwili na akili ili kila mtoto awe na nguvu ya kujifunza na kuota ndoto.",
                "We address physical and mental health so every child has the strength to learn and dream.",
            ),
            "items": [
                {"icon": "health", "title": t("Huduma za Matibabu", "Medical Care"), "body": t("Ufuatiliaji wa afya, dawa na rufaa kwa wataalamu pale inapohitajika.", "Health monitoring, medication and referrals to specialists when needed.")},
                {"icon": "leaf", "title": t("Lishe Bora", "Good Nutrition"), "body": t("Milo yenye virutubisho vinavyosaidia ukuaji na kinga ya mwili.", "Meals with nutrients that support growth and immunity.")},
                {"icon": "shield", "title": t("Usafi na Kinga", "Hygiene and Prevention"), "body": t("Mazingira safi na elimu ya afya kwa watoto na walezi.", "Clean environments and health education for children and caregivers.")},
            ],
        },
        "stats": {
            "eyebrow": t("Afya kwa Nambari", "Health in Numbers"),
            "heading": t("Tunatunza afya ya kila mtoto", "Caring for every child's health"),
            "items": [
                {"value": "3", "suffix": "", "label": t("Milo kwa Siku", "Meals per Day"), "note": t("Lishe bora", "Good nutrition")},
                {"value": "100", "suffix": "%", "label": t("Ufuatiliaji", "Monitoring"), "note": t("Afya ya kila mtoto", "Every child's health")},
                {"value": "24", "suffix": "/7", "label": t("Msaada wa Malezi", "Care Support"), "note": t("Kila siku", "Every day")},
            ],
        },
        "cta": {
            "title": t("Saidia afya ya mtoto", "Support a child's health"),
            "body": t("Mchango wako unaleta milo yenye lishe, dawa na huduma za afya.", "Your gift brings nutritious meals, medicine and health care."),
            "primary_label": t("Changia Afya", "Support Health"),
            "primary_url": "core:donate",
            "secondary_label": t("Zungumza Nasi", "Talk to Us"),
            "secondary_url": "core:contact",
        },
    },
    "programs/ujuzi-na-uwezeshaji": {
        "title": t("Ujuzi na Uwezeshaji", "Skills and Empowerment"),
        "eyebrow": t("Programu Zetu", "Our Programs"),
        "parent": t("Programu Zetu", "Our Programs"),
        "parent_url": "core:programs",
        "subtitle": t(
            "Mafunzo ya ujuzi wa maisha, uongozi na mwongozo wa kazi kwa vijana wa HOCET.",
            "Life skills, leadership and career guidance training for HOCET young people.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Wanafunzi wakijifunza kwa pamoja", "Students learning together"),
        "intro": {
            "eyebrow": t("Ujuzi na Uwezeshaji", "Skills and Empowerment"),
            "heading": t("Tunawapa vijana zana za maisha", "Giving young people tools for life"),
            "paragraphs": [
                t(
                    "Mafunzo yetu ya ujuzi wa maisha yanawapa vijana uwezo wa kuchukua maamuzi bora, kuwasiliana vyema na kujenga maisha yenye lengo.",
                    "Our life skills training empowers young people to make good decisions, communicate effectively and build purposeful lives.",
                ),
                t(
                    "Tunatoa mwongozo wa kazi, uongozi na ujasiriamali ili vijana wawe tayari kuingia katika maisha ya kujitegemea.",
                    "We offer career guidance, leadership and entrepreneurship training so young people are ready for independent living.",
                ),
            ],
            "image": "img/hero/hero-2.jpg",
            "image_alt": t("Vijana wakiwa pamoja", "Young people together"),
            "caption": t("Kila kijana ana uwezo wa kuongoza maisha yake.", "Every young person can lead their own life."),
            "highlights": [
                t("Ujuzi wa maisha", "Life skills"),
                t("Uongozi", "Leadership"),
                t("Mwongozo wa kazi", "Career guidance"),
                t("Ujasiriamali", "Entrepreneurship"),
            ],
        },
        "cards": {
            "eyebrow": t("Kile Tunachotoa", "What We Provide"),
            "heading": t("Kuwajenga vijana wa kesho", "Building tomorrow's young people"),
            "lead": t(
                "Tunawaandaa vijana kwa changamoto za maisha na fursa za kazi.",
                "We prepare young people for life's challenges and work opportunities.",
            ),
            "items": [
                {"icon": "lightbulb", "title": t("Ujuzi wa Maisha", "Life Skills"), "body": t("Mawasiliano, maamuzi, usimamizi wa fedha na kujithamini.", "Communication, decision-making, money management and self-esteem.")},
                {"icon": "users", "title": t("Uongozi", "Leadership"), "body": t("Kujenga ujasiri wa kuongoza na kushirikisha wengine.", "Building the confidence to lead and include others.")},
                {"icon": "briefcase", "title": t("Mwongozo wa Kazi", "Career Guidance"), "body": t("Kuwasaidia vijana kugundua vipaji na kuchagua njia za kazi.", "Helping young people discover their talents and choose career paths.")},
            ],
        },
        "stats": {
            "eyebrow": t("Uwezeshaji kwa Nambari", "Empowerment in Numbers"),
            "heading": t("Kila kijana ana ndoto", "Every young person has a dream"),
            "items": [
                {"value": "100", "suffix": "%", "label": t("Dhamira", "Dedication"), "note": t("Kwa kila kijana", "To every young person")},
                {"value": "4", "suffix": "", "label": t("Nguzo za Programu", "Program Pillars"), "note": t("Ujuzi, uongozi, kazi na ujasiriamali", "Skills, leadership, career and enterprise")},
                {"value": "1", "suffix": ":", "label": t("Mentor kwa Kijana", "Mentor per Young Person"), "note": t("Mwongozo wa karibu", "Close guidance")},
            ],
        },
        "cta": {
            "title": t("Saidia kijana kujenga mustakabali wake", "Help a young person build their future"),
            "body": t("Mchango wako unasaidia mafunzo, mwongozo na zana za maisha kwa vijana.", "Your gift supports training, mentorship and life tools for young people."),
            "primary_label": t("Changia Uwezeshaji", "Support Empowerment"),
            "primary_url": "core:donate",
            "secondary_label": t("Kujitolea", "Volunteer"),
            "secondary_url": "core:volunteer",
        },
    },
    "gallery": {
        "title": t("Gallery", "Gallery"),
        "eyebrow": t("Gallery", "Gallery"),
        "subtitle": t(
            "Nyakati za furaha na maisha ya kila siku katika kituo cha HOCET.",
            "Moments of joy and everyday life at the HOCET centre.",
        ),
        "image": "img/hero/hero-2.jpg",
        "image_alt": t("Tabasamu za watoto wa HOCET", "Smiles of HOCET children"),
        "intro": {
            "eyebrow": t("Picha Zetu", "Our Photos"),
            "heading": t("Picha zinasimulia hadithi yetu", "Photos tell our story"),
            "paragraphs": [
                t(
                    "Kila picha ni kumbukumbu ya maisha, furaha na kujifunza pamoja. Karibu uone maisha ya HOCET kwa macho yetu.",
                    "Every photo is a memory of life, joy and learning together. Welcome to see HOCET life through our eyes.",
                ),
            ],
            "image": "img/hero/hero-1.jpg",
            "image_alt": t("Watoto wa HOCET wakicheka", "HOCET children laughing"),
            "caption": t("Karibu HOCET.", "Welcome to HOCET."),
            "highlights": [
                t("Picha za Shule", "School Photos"),
                t("Maisha ya Wanafunzi", "Student Life"),
                t("Matukio", "Events"),
            ],
        },
        "gallery": {
            "eyebrow": t("Picha", "Gallery"),
            "heading": t("Nyakati za furaha kutoka HOCET", "Moments of joy from HOCET"),
            "items": [
                {"image": "img/hero/hero-1.jpg", "title": t("Furaha ya Kila Siku", "Everyday Joy"), "caption": t("Tabasamu zinazotokana na malezi na upendo.", "Smiles born from care and love.")},
                {"image": "img/hero/hero-2.jpg", "title": t("Ushirikiano", "Togetherness"), "caption": t("Watoto wa HOCET wakiwa pamoja nje ya madarasa.", "HOCET children together outside the classrooms.")},
                {"image": "img/hero/hero-3.jpg", "title": t("Tabasamu", "Smiles"), "caption": t("Watoto wakifurahia muda wa pamoja.", "Children enjoying time together.")},
                {"image": "img/hero/hero-4.jpg", "title": t("Kujifunza", "Learning"), "caption": t("Wanafunzi wakimsikiliza mwalimu darasani.", "Students listening to their teacher in class.")},
            ],
        },
        "cards": {
            "eyebrow": t("Sehemu za Gallery", "Gallery Sections"),
            "heading": t("Chagua albamu unayotaka kuona", "Choose an album to explore"),
            "items": [
                {"icon": "book", "title": t("Picha za Shule", "School Photos"), "body": t("Madarasa, shule na mazingira ya kujifunzia.", "Classrooms, school and learning spaces."), "url": "core:gallery_school"},
                {"icon": "users", "title": t("Maisha ya Wanafunzi", "Student Life"), "body": t("Michezo, urafiki na maisha ya kila siku.", "Play, friendship and everyday life."), "url": "core:gallery_student_life"},
                {"icon": "calendar", "title": t("Matukio", "Events"), "body": t("Sherehe, ziara na matukio maalum ya HOCET.", "Celebrations, visits and special HOCET events."), "url": "core:gallery_events"},
            ],
        },
        "cta": {
            "title": t("Karibu ujionee HOCET", "Come and see HOCET for yourself"),
            "body": t("Panga ziara na utembelee kituo chetu. Tunafurahi kukukaribisha.", "Plan a visit to our centre. We would be happy to welcome you."),
            "primary_label": t("Wasiliana Nasi", "Contact Us"),
            "primary_url": "core:contact",
            "secondary_label": t("Rudi Nyumbani", "Back Home"),
            "secondary_url": "core:home",
        },
    },
    "gallery/picha-za-shule": {
        "title": t("Picha za Shule", "School Photos"),
        "eyebrow": t("Gallery", "Gallery"),
        "parent": t("Gallery", "Gallery"),
        "parent_url": "core:gallery",
        "subtitle": t(
            "Madarasa, wanafunzi na mazingira ya kujifunzia katika shule ya HOCET.",
            "Classrooms, students and learning spaces at the HOCET school.",
        ),
        "image": "img/hero/hero-4.jpg",
        "image_alt": t("Wanafunzi darasani", "Students in class"),
        "intro": {
            "eyebrow": t("Gallery", "Gallery"),
            "heading": t("Darasani na shuleni", "In the classroom and at school"),
            "paragraphs": [
                t(
                    "Shule yetu ni mahali panapotokea ndoto. Hapa ni picha za wanafunzi wetu wakijifunza, wakicheza na kukua pamoja.",
                    "Our school is where dreams begin. Here are photos of our students learning, playing and growing together.",
                ),
            ],
            "image": "img/hero/hero-1.jpg",
            "image_alt": t("Wanafunzi wakiwa pamoja", "Students together"),
            "caption": t("Elimu kwa kila mtoto.", "Education for every child."),
            "highlights": [
                t("Madarasa", "Classrooms"),
                t("Walimu", "Teachers"),
                t("Vifaa vya kujifunzia", "Learning materials"),
                t("Mazingira salama", "Safe environment"),
            ],
        },
        "gallery": {
            "eyebrow": t("Picha za Shule", "School Photos"),
            "heading": t("Maisha ya darasani", "Life in the classroom"),
            "items": [
                {"image": "img/hero/hero-4.jpg", "title": t("Kujifunza", "Learning"), "caption": t("Wanafunzi wakimsikiliza mwalimu darasani.", "Students listening to their teacher in class.")},
                {"image": "img/hero/hero-1.jpg", "title": t("Furaha ya Shule", "School Joy"), "caption": t("Tabasamu za wanafunzi wetu.", "Smiles from our students.")},
                {"image": "img/hero/hero-2.jpg", "title": t("Ushirikiano", "Togetherness"), "caption": t("Wanafunzi wakiwa pamoja shuleni.", "Students together at school.")},
                {"image": "img/hero/hero-3.jpg", "title": t("Mapumziko", "Break Time"), "caption": t("Muda wa mapumziko na michezo.", "Time for breaks and play.")},
            ],
        },
        "cta": {
            "title": t("Saidia shule yetu", "Support our school"),
            "body": t("Mchango wako unasaidia vitabu, dawati na mazingira bora ya kujifunzia.", "Your gift supports books, desks and better learning spaces."),
            "primary_label": t("Changia Elimu", "Support Education"),
            "primary_url": "core:donate",
            "secondary_label": t("Programu ya Elimu", "Education Program"),
            "secondary_url": "core:program_education",
        },
    },
    "gallery/maisha-ya-wanafunzi": {
        "title": t("Maisha ya Wanafunzi", "Student Life"),
        "eyebrow": t("Gallery", "Gallery"),
        "parent": t("Gallery", "Gallery"),
        "parent_url": "core:gallery",
        "subtitle": t(
            "Michezo, urafiki na maisha ya kila siku ya watoto wa HOCET.",
            "Play, friendship and everyday life for HOCET children.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wakicheka", "Children laughing"),
        "intro": {
            "eyebrow": t("Gallery", "Gallery"),
            "heading": t("Utoto wenye furaha", "A joyful childhood"),
            "paragraphs": [
                t(
                    "Mbali na masomo, watoto wetu wanacheza, wanacheka na kujenga urafiki. Hizi ni picha za maisha yao ya kila siku.",
                    "Beyond lessons, our children play, laugh and build friendships. These are photos from their everyday life.",
                ),
            ],
            "image": "img/hero/hero-2.jpg",
            "image_alt": t("Watoto wakiwa pamoja", "Children together"),
            "caption": t("Kila siku ni nafasi ya kukua.", "Every day is a chance to grow."),
            "highlights": [
                t("Michezo", "Play"),
                t("Urafiki", "Friendship"),
                t("Sanaa", "Arts"),
                t("Furaha", "Joy"),
            ],
        },
        "gallery": {
            "eyebrow": t("Maisha ya Wanafunzi", "Student Life"),
            "heading": t("Furaha na urafiki", "Joy and friendship"),
            "items": [
                {"image": "img/hero/hero-1.jpg", "title": t("Furaha", "Joy"), "caption": t("Tabasamu za kila siku.", "Everyday smiles.")},
                {"image": "img/hero/hero-3.jpg", "title": t("Michezo", "Play"), "caption": t("Watoto wakifurahia muda wa pamoja.", "Children enjoying time together.")},
                {"image": "img/hero/hero-2.jpg", "title": t("Urafiki", "Friendship"), "caption": t("Watoto wakiwa pamoja nje ya madarasa.", "Children together outside the classrooms.")},
                {"image": "img/hero/hero-4.jpg", "title": t("Kujifunza Pamoja", "Learning Together"), "caption": t("Wanafunzi wakimsikiliza mwalimu.", "Students listening to their teacher.")},
            ],
        },
        "cta": {
            "title": t("Msaada wako unaleta furaha", "Your support brings joy"),
            "body": t("Kuchangia kunahakikisha watoto wanapata malezi, chakula na nafasi ya kucheka kila siku.", "Giving ensures children receive care, food and a reason to smile every day."),
            "primary_label": t("Changia Sasa", "Donate Now"),
            "primary_url": "core:donate",
            "secondary_label": t("Wasiliana Nasi", "Contact Us"),
            "secondary_url": "core:contact",
        },
    },
    "gallery/matukio": {
        "title": t("Matukio", "Events"),
        "eyebrow": t("Gallery", "Gallery"),
        "parent": t("Gallery", "Gallery"),
        "parent_url": "core:gallery",
        "subtitle": t(
            "Sherehe, ziara na matukio maalum yanayounganisha jamii ya HOCET.",
            "Celebrations, visits and special events that bring the HOCET community together.",
        ),
        "image": "img/hero/hero-3.jpg",
        "image_alt": t("Watoto kwenye tukio", "Children at an event"),
        "intro": {
            "eyebrow": t("Gallery", "Gallery"),
            "heading": t("Tunapoadhimisha pamoja", "When we celebrate together"),
            "paragraphs": [
                t(
                    "Matukio ni fursa ya kukutana, kushirikiana na kusherehekea mafanikio ya watoto wetu. Hizi ni kumbukumbu za matukio yetu.",
                    "Events are opportunities to meet, share and celebrate our children's achievements. These are memories from our events.",
                ),
            ],
            "image": "img/hero/hero-1.jpg",
            "image_alt": t("Watu wakishangilia", "People celebrating"),
            "caption": t("Jamii moja, furaha moja.", "One community, one joy."),
            "highlights": [
                t("Sherehe za shule", "School celebrations"),
                t("Ziara za wadau", "Partner visits"),
                t("Michezo na sanaa", "Sports and arts"),
                t("Siku za kumbukumbu", "Special days"),
            ],
        },
        "gallery": {
            "eyebrow": t("Matukio", "Events"),
            "heading": t("Kumbukumbu za matukio", "Event memories"),
            "items": [
                {"image": "img/hero/hero-3.jpg", "title": t("Sherehe", "Celebration"), "caption": t("Watoto wakifurahia siku maalum.", "Children enjoying a special day.")},
                {"image": "img/hero/hero-1.jpg", "title": t("Michezo", "Sports"), "caption": t("Michezo na furaha kwa pamoja.", "Sports and joy together.")},
                {"image": "img/hero/hero-2.jpg", "title": t("Ziara", "Visits"), "caption": t("Wageni wakikutana na watoto wetu.", "Guests meeting our children.")},
                {"image": "img/hero/hero-4.jpg", "title": t("Sanaa", "Arts"), "caption": t("Uwasilishaji wa sanaa na vipaji.", "Showcasing art and talent.")},
            ],
        },
        "cta": {
            "title": t("Jiunge nasi kwenye tukio lijalo", "Join us at the next event"),
            "body": t("Wasiliana nasi kujua matukio yajayo na jinsi ya kushiriki.", "Contact us to learn about upcoming events and how to take part."),
            "primary_label": t("Wasiliana Nasi", "Contact Us"),
            "primary_url": "core:contact",
            "secondary_label": t("Rudi Gallery", "Back to Gallery"),
            "secondary_url": "core:gallery",
        },
    },
    "involved": {
        "title": t("Get Involved", "Get Involved"),
        "eyebrow": t("Jiunge Nasi", "Get Involved"),
        "subtitle": t(
            "Kuna njia nyingi za kuunga mkono kazi ya HOCET. Chagua njia inayokufaa leo.",
            "There are many ways to support HOCET's work. Choose the one that suits you today.",
        ),
        "image": "img/hero/hero-2.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
        "intro": {
            "eyebrow": t("Jiunge Nasi", "Get Involved"),
            "heading": t("Mchango wako unabadilisha maisha", "Your contribution changes lives"),
            "paragraphs": [
                t(
                    "Unaweza kuchangia mradi, kufadhili mtoto, kujitolea muda wako au kusaidia shule yetu. Kila msaada unaleta tofauti.",
                    "You can give to a project, sponsor a child, volunteer your time or support our school. Every contribution makes a difference.",
                ),
                t(
                    "Timu yetu iko tayari kukusaidia kuchagua njia bora ya kushiriki na kukujulisha jinsi mchango wako unavyotumika.",
                    "Our team is ready to help you choose the best way to get involved and to show you how your contribution is used.",
                ),
            ],
            "image": "img/hero/hero-1.jpg",
            "image_alt": t("Watoto wakicheka", "Children laughing"),
            "caption": t("Pamoja tunaweza zaidi.", "Together we can do more."),
            "highlights": [
                t("Changia mradi", "Give to a project"),
                t("Fadhili mtoto", "Sponsor a child"),
                t("Jitolee", "Volunteer"),
                t("Saidia shule", "Support the school"),
            ],
        },
        "cards": {
            "eyebrow": t("Njia za Kusaidia", "Ways to Help"),
            "heading": t("Chagua jinsi unavyotaka kushiriki", "Choose how you want to get involved"),
            "lead": t(
                "Kila njia ina mchango wake katika kuwapa watoto maisha bora.",
                "Every path contributes to giving children better lives.",
            ),
            "items": [
                {"icon": "heart", "title": t("Changia", "Donate"), "body": t("Saidia miradi yetu ya ujenzi, ukabati, afya na elimu.", "Support our construction, renovation, health and education projects."), "url": "core:donate"},
                {"icon": "users", "title": t("Fadhili Mtoto", "Sponsor a Child"), "body": t("Toa msaada wa kudumu kwa elimu, afya na malezi ya mtoto.", "Give ongoing support for a child's education, health and care."), "url": "core:sponsor_child"},
                {"icon": "hands", "title": t("Jitolee", "Volunteer"), "body": t("Toa muda na ujuzi wako kwa manufaa ya watoto wetu.", "Give your time and skills for the benefit of our children."), "url": "core:volunteer"},
                {"icon": "graduation", "title": t("Shule Yetu", "Our School"), "body": t("Jifunze kuhusu shule ya elimu bure na njia za kuisaidia.", "Learn about our free education school and how to support it."), "url": "core:our_school"},
            ],
        },
        "cta": {
            "title": t("Huna uhakika wa kuanzia?", "Not sure where to start?"),
            "body": t("Wasiliana nasi na timu yetu itakusaidia kuchagua njia inayokufaa.", "Contact us and our team will help you choose the right way to help."),
            "primary_label": t("Wasiliana Nasi", "Contact Us"),
            "primary_url": "core:contact",
            "secondary_label": t("Changia Sasa", "Donate Now"),
            "secondary_url": "core:donate",
        },
    },
    "donate": {
        "title": t("Changia", "Donate"),
        "eyebrow": t("Jiunge Nasi", "Get Involved"),
        "parent": t("Get Involved", "Get Involved"),
        "parent_url": "core:involved",
        "subtitle": t(
            "Chagua mradi na uanze kuchangia leo. Kila mchango unaleta matumaini.",
            "Choose a project and start giving today. Every gift brings hope.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
        "intro": {
            "eyebrow": t("Kuchangia", "Giving"),
            "heading": t("Mchango wako unabadilisha maisha ya mtoto leo", "Your gift changes a child's life today"),
            "paragraphs": [
                t(
                    "Kila mchango unaleta chakula, elimu, dawa na matumaini. Chagua mradi hapa chini au wasiliana nasi kwa njia nyingine za kuchangia.",
                    "Every gift brings food, education, medicine and hope. Choose a project below or contact us for other ways to give.",
                ),
                t(
                    "Tunatoa risiti na taarifa za matumizi ya michango kwa wadau wetu. Uwazi ni sehemu ya maadili yetu.",
                    "We provide receipts and reports on how contributions are used to our supporters. Transparency is part of our values.",
                ),
            ],
            "image": "img/hero/hero-2.jpg",
            "image_alt": t("Watoto wakicheka", "Children smiling"),
            "caption": t("Kila mchango unahesabika.", "Every contribution counts."),
            "highlights": [
                t("Elimu bure", "Free education"),
                t("Chakula na afya", "Food and health"),
                t("Malazi salama", "Safe shelter"),
                t("Ujuzi wa maisha", "Life skills"),
            ],
            "image_cta_label": t("Tembelea Miradi", "Explore Projects"),
            "image_cta_url": "#projects",
        },
        "steps": {
            "eyebrow": t("Jinsi ya Kuchangia", "How to Give"),
            "heading": t("Hatua tatu rahisi", "Three simple steps"),
            "items": [
                {"number": "01", "title": t("Chagua Mradi", "Choose a Project"), "body": t("Angalia miradi yetu na uchague unayotaka kuisadia.", "Browse our projects and choose the one you want to support.")},
                {"number": "02", "title": t("Tuma Ahadi", "Send a Pledge"), "body": t("Jaza fomu ya ahadi ya mchango kwenye ukurasa wa mradi.", "Fill in the pledge form on the project page.")},
                {"number": "03", "title": t("Kamilisha Mchango", "Complete Your Gift"), "body": t("Timu yetu itawasiliana nawe kukamilisha mchango kwa usalama.", "Our team will contact you to complete your gift securely.")},
            ],
        },
        "cta": {
            "title": t("Unahitaji msaada wa kuchangia?", "Need help with giving?"),
            "body": t("Wasiliana nasi kwa simu au barua pepe na tutakuelekeza kwa hatua.", "Call or email us and we will guide you through the process."),
            "primary_label": t("Wasiliana Nasi", "Contact Us"),
            "primary_url": "core:contact",
            "secondary_label": t("Fadhili Mtoto", "Sponsor a Child"),
            "secondary_url": "core:sponsor_child",
        },
    },
    "get-involved/our-school": {
        "title": t("Shule Yetu", "Our School"),
        "eyebrow": t("Jiunge Nasi", "Get Involved"),
        "parent": t("Get Involved", "Get Involved"),
        "parent_url": "core:involved",
        "subtitle": t(
            "Shule ya sekondari inayotoa elimu bure kwa watoto yatima na waishio katika mazingira hatarishi, Form 1 hadi Form 4.",
            "A secondary school offering free education to orphans and vulnerable children, Form 1 to Form 4.",
        ),
        "image": "img/hero/hero-4.jpg",
        "image_alt": t("Shule ya HOCET", "HOCET school"),
        "intro": {
            "eyebrow": t("Utangulizi na Historia", "Introduction & History"),
            "heading": t("HOCET Secondary School (HSS)", "HOCET Secondary School (HSS)"),
            "paragraphs": [
                t(
                    "Co-founded by HOCET and Kujali International in 2007, HSS is a self-sustainable secondary boarding school dedicated to providing high-quality education, life skills training, and a safe, enriching environment for orphaned and vulnerable youth in Tanzania.",
                    "Co-founded by HOCET and Kujali International in 2007, HSS is a self-sustainable secondary boarding school dedicated to providing high-quality education, life skills training, and a safe, enriching environment for orphaned and vulnerable youth in Tanzania.",
                ),
                t(
                    "The land and property are legally owned by HOCET, and we are committed to ensuring every student develops the academic skills, intellectual habits, and character traits needed to become healthy, productive citizens and leaders in 21st-century Tanzania.",
                    "The land and property are legally owned by HOCET, and we are committed to ensuring every student develops the academic skills, intellectual habits, and character traits needed to become healthy, productive citizens and leaders in 21st-century Tanzania.",
                ),
            ],
            "image": "img/hero/hero-1.jpg",
            "image_alt": t("Wanafunzi wa HOCET", "HOCET students"),
            "caption": t("HSS — elimu bure na malezi kwa vijana waliopo hatarini.", "HSS — free education and care for vulnerable youth."),
            "highlights": [
                t("Kuanzishwa mwaka 2007", "Founded in 2007"),
                t("HOCET na Kujali International", "HOCET and Kujali International"),
                t("Shule ya bweni Form 1–4", "Boarding school Form 1–4"),
                t("Elimu bure kabisa", "Fully free education"),
            ],
            "donate": True,
        },
        "cards": {
            "eyebrow": t("Kuhusu Shule", "About the School"),
            "heading": t("Kile kinachofanya shule yetu tofauti", "What makes our school different"),
            "lead": t(
                "Tunajenga msingi imara wa elimu, tabia na ujuzi wa maisha.",
                "We build a strong foundation of academics, character and life skills.",
            ),
            "items": [
                {"icon": "book", "title": "Free Education", "body": "HSS does not charge school fees to its students. We are committed to providing free education to ensure that orphaned and vulnerable children have access to a world-class learning environment."},
                {"icon": "graduation", "title": "Academic Potential", "body": "HSS admits students based on economic need (household income less than 20,000 Tsh/month) and high academic potential."},
                {"icon": "users", "title": "Inclusive Community", "body": "We maintain a student body composed of at least 50% female students and reserve 25% of seats for students from surrounding villages."},
            ],
        },
        "stats": {
            "eyebrow": t("Mafanikio ya Shule", "School Achievements"),
            "heading": t("Matunda ya miaka zaidi ya ishirini", "The results of more than twenty years"),
            "lead": t(
                "Kila mwanafunzi anayehitimu ni ushahidi wa nguvu ya elimu bure na ufuatiliaji wa karibu.",
                "Every graduate is proof of the power of free education and close mentorship.",
            ),
            "donate": True,
            "items": [
                {"value": "2007", "suffix": "", "label": "HSS Founded", "note": "By HOCET and Kujali International"},
                {"value": "50", "suffix": "%", "label": "Female Students", "note": "At least half of the student body"},
                {"value": "25", "suffix": "%", "label": "Village Seats", "note": "Reserved for surrounding villages"},
                {"value": "15", "suffix": "", "label": "Dairy Cows", "note": "Milk for students and income"},
            ],
        },
        "timeline": {
            "eyebrow": t("Mafanikio ya Shule", "School Achievements"),
            "heading": t("Safari yetu ya mafanikio", "Our journey of achievement"),
            "donate": True,
            "items": [
                {"year": "2002", "title": "HOCET is founded", "body": "A day center in Hananasif, Dar es Salaam, serving thirty orphaned children with meals, medical care and tutoring."},
                {"year": "2007", "title": "HSS is co-founded", "body": "HOCET and Kujali International establish a self-sustainable secondary boarding school for orphaned and vulnerable youth."},
                {"year": "2018", "title": "Sustainability projects grow", "body": "Agricultural and entrepreneurship projects expand so students learn practical skills and the school earns an income."},
                {"year": "2024", "title": "15 dairy cows", "body": "The dairy cattle project provides fresh milk for students and the local community while generating income."},
            ],
        },
        "features": {
            "eyebrow": t("Miradi Nje ya Elimu", "Extracurricular & Projects"),
            "heading": t("Kujifunza kwa vitendo: kilimo na ufugaji", "Learning by doing: agriculture and livestock"),
            "lead": t(
                "Shule yetu ina shamba na mradi wa ufugaji. Wanafunzi hutumia ujuzi wa darasani kwenye shamba, kujipatia ujuzi wa maisha na kusaidia shule kujipatia kipato.",
                "Our school has a farm and a livestock project. Students apply classroom knowledge in the field, gain life skills and help the school earn an income.",
            ),
            "donate": True,
            "items": [
                {
                    "icon": "heart",
                    "image": "img/shop/livestock.jpg",
                    "eyebrow": "Poultry Production",
                    "title": "Incubators and chickens",
                    "paragraphs": [
                        "Beyond the classroom, HOCET runs agricultural and entrepreneurship projects to ensure sustainability. Our students and staff manage incubator machines and raise chickens for food and sale.",
                    ],
                    "highlights": [
                        "Managing incubator machines",
                        "Chickens for school meals",
                        "Surplus sold for income",
                    ],
                },
                {
                    "icon": "leaf",
                    "image": "img/shop/farm.jpg",
                    "eyebrow": "Dairy Cattle Project",
                    "title": "15 cows, milk and income",
                    "paragraphs": [
                        "The school currently cares for 15 cows. They provide fresh milk for students and the local community, and the project generates income that supports the school.",
                    ],
                    "highlights": [
                        "15 cows in the herd",
                        "Fresh milk for students",
                        "Income for the local community",
                    ],
                },
                {
                    "icon": "leaf",
                    "image": "img/hero/hero-2.jpg",
                    "eyebrow": "Horticulture",
                    "title": "Onions, spinach and peppers",
                    "paragraphs": [
                        "Students cultivate onions, spinach, and peppers (pilipili hoho) to supply the school kitchen and sell surplus in town, learning practical agriculture and entrepreneurship.",
                    ],
                    "highlights": [
                        "Vegetables for the school kitchen",
                        "Surplus sold in town",
                        "Hands-on farming skills",
                    ],
                },
            ],
        },
        "steps": {
            "eyebrow": "Governance",
            "heading": "Our Leadership Structure",
            "lead": "HSS is governed by a three-tiered leadership structure to ensure operational excellence and accountability:",
            "items": [
                {"number": "1", "title": "HSS Board of Directors", "body": "Oversees policies, budgets, and governance."},
                {"number": "2", "title": "HSS Secretariat", "body": "Oversees operations, programs, and human resources."},
                {"number": "3", "title": "HSS Administration", "body": "Provides day-to-day local school leadership, including the School Manager, Accountant, Counselor, and Nurse."},
            ],
        },
        "accordion": {
            "eyebrow": "Policies & Commitments",
            "heading": "Vision, Admissions & Our Pledge",
            "lead": "The policies and commitments that guide life at HSS.",
            "items": [
                {
                    "title": "Our Vision & Goals",
                    "paragraphs": [
                        "A Tanzania where orphaned and vulnerable youth have access to a world-class education, entrepreneurial leadership training, and a safe, caring, and enriching learning community.",
                    ],
                    "list": [
                        "Promoting a commitment to excellence, truth, and personal integrity within the school community.",
                        "Implementing an educational program that empowers students to develop their intellectual, spiritual, emotional, and physical gifts.",
                        "Cultivating empathy, awareness of the needs of others, and respect for diversity.",
                        "Encouraging students to pursue self-reliance, independent thinking, and moral strength.",
                        "Fostering a love for learning, care for self and others, and a commitment to social environmental responsibility.",
                    ],
                },
                {
                    "title": "Admissions & Target Student Profile",
                    "paragraphs": [
                        "HSS seeks to serve students who are characterized as 'vulnerable' due to the lack of able caregivers or extreme economic hardship.",
                    ],
                    "list": [
                        "Must demonstrate high academic potential through admissions testing.",
                        "Household net income of less than 20,000 Tsh per month per household member.",
                        "Ages 13-18, eligible to begin Form I.",
                        "The student body is composed of at least 50% female students.",
                        "25% of seats are reserved for students from surrounding villages (such as Funza, Bweni, Shungubweni, etc.).",
                    ],
                },
                {
                    "title": "A Safe and Enriching Environment",
                    "paragraphs": [
                        "Our boarding school provides a comprehensive learning environment, including science laboratories, a girl's dormitory, and a kitchen. We utilize renewable energies and sustainable agricultural practices (such as our shamba and poultry projects) to minimize our ecological footprint and teach students stewardship.",
                    ],
                },
                {
                    "title": "Our Pledge to Students",
                    "paragraphs": [],
                    "list": [
                        "We will work to make the process of learning enjoyable, interactive, and rigorous.",
                        "We will support all students in the learning process, acknowledging the variety of learning styles.",
                        "We will continue to engage in professional development to improve our teaching practice.",
                        "We will promote and support all student efforts to develop as leaders and contributing members of society.",
                    ],
                },
            ],
        },
        "gallery": {
            "eyebrow": t("Picha za Shule", "School Photos"),
            "heading": t("Maisha ya shule yetu", "Life at our school"),
            "items": [
                {"image": "img/hero/hero-4.jpg", "title": t("Darasani", "In Class"), "caption": t("Wanafunzi wakijifunza pamoja.", "Students learning together.")},
                {"image": "img/hero/hero-1.jpg", "title": t("Shule", "School"), "caption": t("Mazingira ya shule yetu.", "Our school environment.")},
                {"image": "img/hero/hero-2.jpg", "title": t("Shamba la shule", "School farm"), "caption": t("Wanafunzi wakijifunza kilimo vitendo.", "Students learning farming practically.")},
            ],
        },
        "cta": {
            "title": t("Saidia shule yetu", "Support our school"),
            "body": t("Mchango wako unasaidia elimu bora kwa watoto wanaohitaji zaidi.", "Your gift supports quality education for children who need it most."),
            "primary_label": t("Changia HOCET", "Support HOCET"),
            "primary_url": "core:donate",
            "secondary_label": t("Duka la HOCET", "HOCET Shop"),
            "secondary_url": "shop:list",
        },
    },
    "get-involved/our-school/staff": {
        "title": t("Wafanyakazi wa Shule", "School Staffs"),
        "eyebrow": t("HOCET Secondary School", "HOCET Secondary School"),
        "parent": t("Shule Yetu", "Our School"),
        "parent_url": "core:our_school",
        "subtitle": t(
            "Kutana na uongozi, walimu na timu ya msaada wanaowatunza na kuwafundisha wanafunzi wetu kila siku.",
            "Meet the leadership, teachers and support team who care for and educate our students every day.",
        ),
        "image": "img/news/sample-classrooms.jpg",
        "image_alt": t("Wafanyakazi wa HOCET Secondary School", "HOCET Secondary School staff"),
        "intro": {
            "eyebrow": t("Watu Wetu", "Our People"),
            "heading": t("Timu iliyo nyuma ya shule", "The team behind the school"),
        },
        "labels": {
            "leadership": t("Uongozi wa Shule", "School Leadership"),
            "teachers": t("Walimu", "Teachers"),
            "support": t("Utawala na Msaada", "Administration & Support"),
            "count_suffix": t("wafanyakazi wameorodheshwa", "staff members listed"),
            "empty": t("Wasifu wa wafanyakazi utaonekana hapa baada ya kuongezwa kwenye staff portal.", "Staff profiles will appear here once they are added in the staff portal."),
        },
    },
    "get-involved/our-school/projects": {
        "title": t("Miradi ya Shule", "School Projects"),
        "eyebrow": t("HOCET Secondary", "HOCET Secondary"),
        "parent": t("Shule Yetu", "Our School"),
        "parent_url": "core:our_school",
        "subtitle": t(
            "Miradi ya wanafunzi wa Form 1 hadi Form 4 inayolisha shule na kufundisha ujuzi wa maisha.",
            "Form 1 to Form 4 student projects that feed the school and teach life skills.",
        ),
        "image": "img/shop/farm.jpg",
        "image_alt": t("Shamba la shule ya HOCET", "HOCET school farm"),
        "intro": {
            "eyebrow": t("Kujifunza Kwa Vitendo", "Learning By Doing"),
            "heading": t("Miradi inayojenga ujuzi na kipato", "Projects that build skills and income"),
            "paragraphs": [
                t(
                    "Kila mradi unawapa wanafunzi wa HOCET Secondary nafasi ya kutumia elimu ya darasani shambani na kwenye ufugaji. Mazao na mifugo kutoka kwenye miradi hii yanapatikana pia kwenye duka la HOCET.",
                    "Every project gives HOCET Secondary students the chance to apply classroom learning on the farm and in livestock care. Produce and livestock from these projects are also available in the HOCET shop.",
                ),
            ],
        },
    },
    "get-involved/sponsor-a-child": {
        "title": t("Fadhili Mtoto", "Sponsor a Child"),
        "eyebrow": t("Jiunge Nasi", "Get Involved"),
        "parent": t("Get Involved", "Get Involved"),
        "parent_url": "core:involved",
        "subtitle": t(
            "Toa msaada wa kudumu unaobadilisha maisha ya mtoto kwa elimu, afya na malezi.",
            "Give ongoing support that transforms a child's life through education, health and care.",
        ),
        "image": "img/hero/hero-2.jpg",
        "image_alt": t("Mtoto wa HOCET", "HOCET child"),
        "intro": {
            "eyebrow": t("Ufadhili wa Mtoto", "Child Sponsorship"),
            "heading": t("Fadhili moja, maisha yaliyobadilika", "One sponsorship, a life transformed"),
            "paragraphs": [
                t(
                    "Ufadhili wa mtoto unahakikisha mtoto anapata elimu, chakula, malazi na huduma za afya kwa mwaka mzima.",
                    "Child sponsorship ensures a child receives education, food, shelter and health care throughout the year.",
                ),
                t(
                    "Tutakupa taarifa za maendeleo ya mtoto wako wa ufadhili na jinsi mchango wako unavyotumika.",
                    "We will provide updates on your sponsored child's progress and how your contribution is used.",
                ),
            ],
            "image": "img/hero/hero-3.jpg",
            "image_alt": t("Watoto wakicheka", "Children smiling"),
            "caption": t("Uwekezaji wa muda mrefu kwa mtoto mmoja.", "A long-term investment in one child."),
            "highlights": [
                t("Elimu ya kila mwaka", "Annual education support"),
                t("Chakula na malazi", "Food and shelter"),
                t("Huduma za afya", "Health care"),
                t("Taarifa za maendeleo", "Progress updates"),
            ],
        },
        "steps": {
            "eyebrow": t("Jinsi Inavyofanya Kazi", "How It Works"),
            "heading": t("Anza ufadhili kwa hatua nne", "Start sponsoring in four steps"),
            "items": [
                {"number": "01", "title": t("Wasiliana Nasi", "Contact Us"), "body": t("Tuambie unataka kufadhili mtoto na maswali yako yote.", "Tell us you want to sponsor a child and share your questions.")},
                {"number": "02", "title": t("Chagua Msaada", "Choose Your Support"), "body": t("Tutakusaidia kuchagua kiwango na aina ya msaada.", "We will help you choose the level and type of support.")},
                {"number": "03", "title": t("Anza Ufadhili", "Begin Sponsorship"), "body": t("Tunakamilisha makubaliano na mchango wako wa kwanza.", "We complete the agreement and your first contribution.")},
                {"number": "04", "title": t("Fuatilia Maendeleo", "Follow Progress"), "body": t("Tutakutumia taarifa za maendeleo ya mtoto mara kwa mara.", "We will send you regular updates on the child's progress.")},
            ],
        },
        "stats": {
            "eyebrow": t("Ufadhili kwa Nambari", "Sponsorship in Numbers"),
            "heading": t("Msaada wa kudumu, matokeo ya kudumu", "Lasting support, lasting results"),
            "items": [
                {"value": "500", "suffix": "+", "label": t("Watoto Waliotunzwa", "Children Supported"), "note": t("Tangu 2002", "Since 2002")},
                {"value": "4", "suffix": "", "label": t("Madarasa ya Elimu", "Education Classes"), "note": t("Form 1 hadi Form 4", "Form 1 to Form 4")},
                {"value": "100", "suffix": "%", "label": t("Dhamira", "Dedication"), "note": t("Kwa kila mtoto", "To every child")},
            ],
        },
        "cta": {
            "title": t("Tayari kufadhili mtoto?", "Ready to sponsor a child?"),
            "body": t("Wasiliana nasi leo ili tuanze safari ya kubadilisha maisha ya mtoto.", "Contact us today to begin the journey of transforming a child's life."),
            "primary_label": t("Wasiliana Nasi", "Contact Us"),
            "primary_url": "core:contact",
            "secondary_label": t("Changia Mradi", "Donate to a Project"),
            "secondary_url": "core:donate",
        },
    },
    "get-involved/volunteer": {
        "title": t("Kujitolea", "Volunteer"),
        "eyebrow": t("Jiunge Nasi", "Get Involved"),
        "parent": t("Get Involved", "Get Involved"),
        "parent_url": "core:involved",
        "subtitle": t(
            "Toa muda na ujuzi wako kuwasaidia watoto wa HOCET kukua na kufanikiwa.",
            "Give your time and skills to help HOCET children grow and succeed.",
        ),
        "image": "img/hero/hero-3.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
        "intro": {
            "eyebrow": t("Kujitolea", "Volunteering"),
            "heading": t("Muda wako unaweza kubadilisha maisha", "Your time can change lives"),
            "paragraphs": [
                t(
                    "Volunteers ni sehemu muhimu ya jamii ya HOCET. Tunakaribisha watu wenye ujuzi na moyo wa kusaidia kushiriki katika shule, malezi na miradi yetu.",
                    "Volunteers are an essential part of the HOCET community. We welcome people with skills and a heart to help in our school, care and projects.",
                ),
                t(
                    "Kila mchango wa muda unahesabika, iwe ni kufundisha, kusoma na watoto, kusaidia matukio au kushiriki ujuzi wako kitaalamu.",
                    "Every contribution of time counts, whether it is teaching, reading with children, helping at events or sharing your professional skills.",
                ),
            ],
            "image": "img/hero/hero-1.jpg",
            "image_alt": t("Watu wakifanya kazi pamoja", "People working together"),
            "caption": t("Pamoja tunaweza kufanya zaidi.", "Together we can do more."),
            "highlights": [
                t("Kufundisha", "Teaching"),
                t("Kusoma na watoto", "Reading with children"),
                t("Kusaidia matukio", "Event support"),
                t("Ujuzi wa kitaalamu", "Professional skills"),
            ],
        },
        "cards": {
            "eyebrow": t("Fursa za Kujitolea", "Volunteer Opportunities"),
            "heading": t("Tafuta nafasi inayokufaa", "Find a role that fits you"),
            "lead": t(
                "Tuna nafasi mbalimbali kulingana na muda na ujuzi wako.",
                "We have a range of opportunities depending on your time and skills.",
            ),
            "items": [
                {"icon": "book", "title": t("Kufundisha", "Teaching"), "body": t("Saidia masomo, mazoezi ya lugha, hesabu au sayansi.", "Help with lessons, language practice, maths or science.")},
                {"icon": "users", "title": t("Malezi na Michezo", "Care and Play"), "body": t("Shiriki katika michezo, sanaa na muda wa kusoma na watoto.", "Take part in sports, arts and reading time with children.")},
                {"icon": "briefcase", "title": t("Ujuzi wa Kitaalamu", "Professional Skills"), "body": t("Toa ujuzi wako katika afya, uhasibu, TEHAMA au usimamizi.", "Share your skills in health, accounting, IT or management.")},
            ],
        },
        "steps": {
            "eyebrow": t("Jinsi ya Kuanza", "How to Start"),
            "heading": t("Hatua za kujitolea", "Volunteering steps"),
            "items": [
                {"number": "01", "title": t("Wasiliana Nasi", "Contact Us"), "body": t("Tuambie unataka kujitolea na ujuzi ulionao.", "Tell us that you would like to volunteer and what skills you have.")},
                {"number": "02", "title": t("Tathmini ya Pamoja", "We Meet"), "body": t("Tutazungumza mahitaji yetu na muda unaoweza kutoa.", "We will discuss our needs and the time you can give.")},
                {"number": "03", "title": t("Anza Kujitolea", "Start Volunteering"), "body": t("Tutakukaribisha kwenye jamii ya HOCET kwa maelekezo na msaada.", "We will welcome you into the HOCET community with guidance and support.")},
            ],
        },
        "cta": {
            "title": t("Tayari kujiunga nasi?", "Ready to join us?"),
            "body": t("Wasiliana nasi leo kujua fursa za kujitolea zilizopo.", "Contact us today to learn about current volunteer opportunities."),
            "primary_label": t("Wasiliana Nasi", "Contact Us"),
            "primary_url": "core:contact",
            "secondary_label": t("Changia Sasa", "Donate Now"),
            "secondary_url": "core:donate",
        },
    },
    "contact": {
        "title": t("Wasiliana Nasi", "Contact Us"),
        "eyebrow": t("Mawasiliano", "Contact"),
        "subtitle": t(
            "Tuko tayari kukusikia. Wasiliana nasi kwa simu, barua pepe au ujumbe.",
            "We are ready to hear from you. Reach us by phone, email or message.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
        "info": {
            "eyebrow": t("Mawasiliano", "Contact"),
            "heading": t("Karibu HOCET", "Welcome to HOCET"),
            "lead": t(
                "Tembelea ofisi zetu, piga simu au tuma ujumbe. Tutafurahi kukusikia.",
                "Visit our offices, call us or send a message. We would love to hear from you.",
            ),
            "channels": [
                {"icon": "location", "title": t("Anwani", "Address"), "lines": [t("Hananasif, Kinondoni", "Hananasif, Kinondoni"), t("Dar es Salaam, Tanzania", "Dar es Salaam, Tanzania")]},
                {"icon": "phone", "title": t("Simu", "Phone"), "lines": [t("+255 784 396 560", "+255 784 396 560")]},
                {"icon": "mail", "title": t("Barua Pepe", "Email"), "lines": [t("info@hocet.or.tz", "info@hocet.or.tz")]},
                {"icon": "clock", "title": t("Saa za Kazi", "Working Hours"), "lines": [t("Jumatatu – Ijumaa", "Monday – Friday"), t("08:00 – 17:00", "08:00 – 17:00")]},
            ],
            "form_heading": t("Tuma Ujumbe", "Send a Message"),
            "form_lead": t(
                "Jaza fomu hapa chini na tutakujibu hivi karibuni.",
                "Fill in the form below and we will get back to you soon.",
            ),
            "form_note": t(
                "Taarifa zako zitahifadhiwa kwa faragha na hazitatumika kwa madhumuni mengine.",
                "Your information will be kept private and will not be used for other purposes.",
            ),
        },
    },
    "staff-login": {
        "title": t("Ingia kwa Watumishi", "Staff Login"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t(
            "Ingia kwa akaunti yako ya mtumishi wa HOCET ili kusimamia maudhui na miradi.",
            "Sign in with your HOCET staff account to manage content and projects.",
        ),
        "image": "img/hero/hero-4.jpg",
        "image_alt": t("Shule ya HOCET", "HOCET school"),
    },
    "dashboard": {
        "title": t("Dashibodi ya Watumishi", "Staff Dashboard"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t(
            "Karibu kwenye eneo la watumishi wa HOCET.",
            "Welcome to the HOCET staff area.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
    },
    "news": {
        "title": t("Habari na Sasisho", "News & Updates"),
        "eyebrow": t("Habari", "News"),
        "subtitle": t(
            "Sasisho za hivi karibuni, matukio na mafanikio kutoka HOCET.",
            "The latest updates, events and stories from HOCET.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
    },
    "news-manage": {
        "title": t("Simamia Habari", "Manage News"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t(
            "Ongeza, hariri au futa habari zinazoonekana kwenye tovuti.",
            "Add, edit or delete the news shown on the website.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
    },
    "news-create": {
        "title": t("Ongeza Habari", "Add News"),
        "eyebrow": t("Simamia Habari", "Manage News"),
        "subtitle": t(
            "Jaza taarifa za habari mpya kisha uiache ichapishwe.",
            "Fill in the details for a new news post and choose whether to publish it.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
    },
    "news-edit": {
        "title": t("Hariri Habari", "Edit News"),
        "eyebrow": t("Simamia Habari", "Manage News"),
        "subtitle": t(
            "Sasisha kichwa, maudhui au picha ya habari hii.",
            "Update the title, content or image of this news post.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
    },
    "shop": {
        "title": t("Duka la HOCET", "HOCET Shop"),
        "eyebrow": t("Duka la HOCET", "HOCET Shop"),
        "subtitle": t(
            "Bidhaa kutoka shuleni na shambani mwa HOCET - kila ununuzi unasaidia watoto.",
            "Products from HOCET's school and farm - every purchase supports the children.",
        ),
        "image": "img/shop/all.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
        "intro": {
            "eyebrow": t("Karibu kwenye Duka", "Welcome to the Shop"),
            "heading": t("Bidhaa zinazobeba matumaini", "Products that carry hope"),
            "paragraphs": [
                t(
                    "Duka la HOCET lina mazao ya shamba letu, mifugo na bidhaa za taasisi. Mapato yote hurudi kwenye elimu, chakula na ustawi wa wanafunzi.",
                    "The HOCET shop features produce from our farm, livestock and branded merchandise. All proceeds go back into education, meals and student wellbeing.",
                )
            ],
            "donate": True,
        },
        "products": {
            "eyebrow": t("Aina za Bidhaa", "Product Categories"),
            "heading": t("Chagua kitakachosaidia HOCET", "Choose a way to support HOCET"),
            "items": [
                {"image": "img/shop/farm.jpg", "title": t("Mazao ya Kilimo", "Farm Products"), "body": t("Mahindi, maharage na mboga kutoka shamba la shule.", "Maize, beans and vegetables from the school farm."), "tag": t("Kilimo", "Farming"), "url": "shop:farm"},
                {"image": "img/shop/livestock.jpg", "title": t("Mifugo", "Livestock"), "body": t("Mbuzi, kuku na samadi kutoka mradi wa ufugaji.", "Goats, poultry and manure from our livestock project."), "tag": t("Ufugaji", "Livestock"), "url": "shop:livestock"},
                {"image": "img/shop/merchandise.jpg", "title": t("Bidhaa za HOCET", "HOCET Merchandise"), "body": t("T-shirt, kofia na mikoba yenye chapa ya HOCET.", "T-shirts, caps and bags branded with HOCET."), "tag": t("Chapa", "Branded"), "url": "shop:merchandise"},
            ],
        },
        "cta": {
            "title": t("Unataka kusaidia bila kununua?", "Want to help without buying?"),
            "body": t("Mchango wako wa moja kwa moja unasaidia elimu bure kwa watoto wa HOCET.", "A direct gift supports free education for HOCET children."),
            "primary_label": t("Changia HOCET", "Support HOCET"),
            "primary_url": "core:donate",
            "secondary_label": t("Shule Yetu", "Our School"),
            "secondary_url": "core:our_school",
        },
    },
    "shop/products": {
        "title": t("Bidhaa Zote", "All Products"),
        "eyebrow": t("Duka la HOCET", "HOCET Shop"),
        "subtitle": t("Tazama bidhaa zote zinazopatikana dukani mwa HOCET.", "Browse all products available in the HOCET shop."),
        "image": "img/shop/all.jpg",
        "image_alt": t("Bidhaa za HOCET", "HOCET products"),
    },
    "shop/order-lookup": {
        "title": t("Angalia Hali ya Oda", "Order Lookup"),
        "eyebrow": t("Duka la HOCET", "HOCET Shop"),
        "subtitle": t("Weka namba ya oda yako kuona hali ya malipo na taarifa za oda.", "Enter your order number to see payment status and order details."),
        "image": "img/shop/merchandise.jpg",
        "image_alt": t("Oda ya HOCET Shop", "HOCET shop order"),
    },
    "shop/track-order": {
        "title": t("Fuatilia Oda", "Track Order"),
        "eyebrow": t("Duka la HOCET", "HOCET Shop"),
        "subtitle": t("Fuatilia oda yako kutoka maandalizi hadi upokeaji au utoaji.", "Track your order from processing to pickup or delivery."),
        "image": "img/shop/livestock.jpg",
        "image_alt": t("Ufuatiliaji wa oda", "Order tracking"),
    },
    "shop/farm": {
        "title": t("Mazao ya Kilimo", "Farm Products"),
        "eyebrow": t("Duka la HOCET", "HOCET Shop"),
        "subtitle": t(
            "Mazao safi kutoka shamba la shule ya HOCET.",
            "Fresh produce from the HOCET school farm.",
        ),
        "image": "img/shop/farm.jpg",
        "image_alt": t("Shamba la shule ya HOCET", "HOCET school farm"),
        "intro": {
            "eyebrow": t("Kilimo", "Agriculture"),
            "heading": t("Mazao yanayolisha na kufundisha", "Crops that feed and teach"),
            "paragraphs": [
                t(
                    "Wanafunzi wetu hulima mahindi, maharage na mboga kwenye shamba la shule. Unaponunua mazao haya, unasaidia kulipa vifaa vya kujifunzia na kuboresha chakula cha wanafunzi.",
                    "Our students grow maize, beans and vegetables on the school farm. Buying this produce helps pay for learning materials and improve student meals.",
                )
            ],
            "donate": True,
        },
        "products": {
            "eyebrow": t("Zinazopatikana", "Available Now"),
            "heading": t("Mazao kutoka shamba letu", "Produce from our farm"),
            "items": [
                {"image": "img/shop/farm.jpg", "title": t("Mahindi", "Maize"), "body": t("Mahindi yaliyovunwa na wanafunzi, kwa chakula au kuuza.", "Maize harvested by students, for meals or sale."), "tag": t("Nafaka", "Grain")},
                {"image": "img/shop/farm.jpg", "title": t("Maharage", "Beans"), "body": t("Maharage safi yanayosaidia lishe ya wanafunzi.", "Fresh beans that support student nutrition."), "tag": t("Kunde", "Legumes")},
                {"image": "img/shop/farm.jpg", "title": t("Mboga mboga", "Vegetables"), "body": t("Mboga zinazolimwa kwa njia ya kilimo hai.", "Vegetables grown using organic methods."), "tag": t("Bustani", "Garden")},
            ],
        },
        "cta": {
            "title": t("Saidia shamba la shule", "Support the school farm"),
            "body": t("Mchango wako unanunua mbegu, zana na vifaa vya kujifunzia kwa wanafunzi.", "Your gift buys seeds, tools and learning materials for students."),
            "primary_label": t("Changia HOCET", "Support HOCET"),
            "primary_url": "core:donate",
            "secondary_label": t("Bidhaa Zote", "All Products"),
            "secondary_url": "shop:list",
        },
    },
    "shop/livestock": {
        "title": t("Mifugo", "Livestock"),
        "eyebrow": t("Duka la HOCET", "HOCET Shop"),
        "subtitle": t(
            "Mifugo na bidhaa zake kutoka mradi wa ufugaji wa HOCET.",
            "Livestock and products from HOCET's husbandry project.",
        ),
        "image": "img/shop/livestock.jpg",
        "image_alt": t("Mradi wa ufugaji wa HOCET", "HOCET livestock project"),
        "intro": {
            "eyebrow": t("Ufugaji", "Livestock"),
            "heading": t("Kufuga kwa ujuzi na faida", "Raising animals with skill and purpose"),
            "paragraphs": [
                t(
                    "Mradi wa mbuzi na kuku unawafundisha wanafunzi kutunza wanyama, kurekodi afya na kusimamia kipato. Mayai, maziwa na samadi hutumika shuleni, na ziada huuzwa ili kugharamia mahitaji ya wanafunzi.",
                    "The goat and poultry project teaches students animal care, health records and income management. Eggs, milk and manure are used at school, and surplus is sold to meet student needs.",
                )
            ],
            "donate": True,
        },
        "products": {
            "eyebrow": t("Zinazopatikana", "Available Now"),
            "heading": t("Bidhaa kutoka mradi wa ufugaji", "Products from our livestock project"),
            "items": [
                {"image": "img/shop/livestock.jpg", "title": t("Mbuzi", "Goats"), "body": t("Mbuzi waliokuzwa kwenye mradi wa shule.", "Goats raised in the school project."), "tag": t("Mifugo", "Livestock")},
                {"image": "img/shop/livestock.jpg", "title": t("Kuku na mayai", "Poultry and eggs"), "body": t("Kuku wa kienyeji na mayai safi kwa lishe.", "Local chickens and fresh eggs for nutrition."), "tag": t("Kuku", "Poultry")},
                {"image": "img/shop/livestock.jpg", "title": t("Samadi", "Manure"), "body": t("Samadi hai inayorutubisha shamba la shule.", "Organic manure that fertilises the school farm."), "tag": t("Kilimo", "Farming")},
            ],
        },
        "cta": {
            "title": t("Saidia mradi wa ufugaji", "Support the livestock project"),
            "body": t("Mchango wako hununua chakula cha wanyama na vifaa vya mafunzo.", "Your gift buys animal feed and training equipment."),
            "primary_label": t("Changia HOCET", "Support HOCET"),
            "primary_url": "core:donate",
            "secondary_label": t("Miradi ya Shule", "School Projects"),
            "secondary_url": "core:our_school",
        },
    },
    "shop/merchandise": {
        "title": t("Bidhaa za HOCET", "HOCET Merchandise"),
        "eyebrow": t("Duka la HOCET", "HOCET Shop"),
        "subtitle": t(
            "Vaa chapa ya HOCET ukiwa unasaidia elimu ya watoto.",
            "Wear the HOCET brand while supporting children's education.",
        ),
        "image": "img/shop/merchandise.jpg",
        "image_alt": t("Bidhaa za chapa ya HOCET", "HOCET branded merchandise"),
        "intro": {
            "eyebrow": t("Chapa Yetu", "Our Brand"),
            "heading": t("Bidhaa ndogo, mchango mkubwa", "Small items, a big difference"),
            "paragraphs": [
                t(
                    "T-shirt, kofia na mikoba vyenye nembo ya HOCET vinatengenezwa kwa ushirikiano na wafanyabiashara wa hapa. Faida yote inarudi kwenye shule yetu.",
                    "T-shirts, caps and bags carrying the HOCET logo are made with local partners. All profits return to our school.",
                )
            ],
            "donate": True,
        },
        "products": {
            "eyebrow": t("Chaguo Zetu", "Our Picks"),
            "heading": t("Bidhaa za chapa ya HOCET", "HOCET branded products"),
            "items": [
                {"image": "img/shop/merchandise.jpg", "title": t("T-shirt ya HOCET", "HOCET T-shirt"), "body": t("T-shirt yenye nembo ya HOCET, saizi mbalimbali.", "T-shirt with the HOCET logo, in various sizes."), "tag": t("Nguo", "Apparel")},
                {"image": "img/shop/merchandise.jpg", "title": t("Kofia ya HOCET", "HOCET Cap"), "body": t("Kofia ya rangi ya HOCET kwa wageni na wanafunzi.", "HOCET-coloured cap for visitors and students."), "tag": t("Vifaa", "Accessories")},
                {"image": "img/shop/merchandise.jpg", "title": t("Mkoba wa HOCET", "HOCET Bag"), "body": t("Mkoba imara wa kubeba vitabu na vifaa.", "Durable bag for books and supplies."), "tag": t("Mifuko", "Bags")},
            ],
        },
        "cta": {
            "title": t("Changia elimu ya watoto", "Support children's education"),
            "body": t("Kama hutaki kununua bidhaa, mchango wa moja kwa moja unakaribishwa.", "If you prefer not to buy, a direct donation is always welcome."),
            "primary_label": t("Changia HOCET", "Support HOCET"),
            "primary_url": "core:donate",
            "secondary_label": t("Bidhaa Zote", "All Products"),
            "secondary_url": "shop:list",
        },
    },
    "our-team": {
        "title": t("Timu Yetu", "Our Team"),
        "eyebrow": t("Jiunge Nasi", "Get Involved"),
        "parent": t("Get Involved", "Get Involved"),
        "parent_url": "core:involved",
        "subtitle": t(
            "Watumishi, walimu na walezi wanaofanya kazi ya HOCET kila siku.",
            "The staff, teachers and caregivers who carry out HOCET's work every day.",
        ),
        "image": "img/hero/hero-4.jpg",
        "image_alt": t("Timu ya HOCET", "HOCET team"),
        "intro": {
            "eyebrow": t("Watumishi na Walimu", "Staff & Teachers"),
            "heading": t("Watu walioko nyuma ya matumaini", "The people behind the hope"),
            "paragraphs": [
                t(
                    "Timu ya HOCET inajumuisha walimu, walezi, wafanyakazi wa shamba na wafadhili wa kijamii. Kila mmoja anachangia kuhakikisha watoto wetu wanalindwa, wanasoma na wanapata fursa ya kujenga maisha bora.",
                    "HOCET's team brings together teachers, caregivers, farm workers and social workers. Each one helps ensure our children are protected, educated and given the chance to build a better life.",
                )
            ],
            "donate": True,
        },
        "cta": {
            "title": t("Saidia timu yetu", "Support our team"),
            "body": t("Mchango wako unawawezesha walimu na walezi wetu kuendelea kuwahudumia watoto.", "Your gift enables our teachers and caregivers to keep serving the children."),
            "primary_label": t("Changia HOCET", "Support HOCET"),
            "primary_url": "core:donate",
            "secondary_label": t("Shule Yetu", "Our School"),
            "secondary_url": "core:our_school",
        },
    },
    "team-manage": {
        "title": t("Simamia Timu", "Manage Team"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t(
            "Ongeza, hariri au futa watumishi wanaoonekana kwenye ukurasa wa Timu Yetu.",
            "Add, edit or delete the staff shown on the Our Team page.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
    },
    "team-create": {
        "title": t("Ongeza Mtumishi", "Add Team Member"),
        "eyebrow": t("Simamia Timu", "Manage Team"),
        "subtitle": t(
            "Jaza taarifa za mtumishi mpya kisha uhifadhi.",
            "Fill in the details for a new team member and save.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
    },
    "team-edit": {
        "title": t("Hariri Mtumishi", "Edit Team Member"),
        "eyebrow": t("Simamia Timu", "Manage Team"),
        "subtitle": t(
            "Sasisha jina, cheo, picha au maelezo ya mtumishi huyu.",
            "Update the name, role, photo or bio of this team member.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
    },
    "orders-manage": {
        "title": t("Simamia Oda", "Manage Orders"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t(
            "Oda zote za bidhaa zilizowasilishwa na wateja.",
            "All product orders submitted by customers.",
        ),
        "image": "img/hero/hero-1.jpg",
        "image_alt": t("Watoto wa HOCET", "HOCET children"),
    },
    "our-teachers": {
        "title": t("Walimu Wetu", "Our Teachers"),
        "eyebrow": t("Jiunge Nasi", "Get Involved"),
        "parent": t("Get Involved", "Get Involved"),
        "parent_url": "core:involved",
        "subtitle": t(
            "Walimu na walezi wanaofundisha na kuwaongoza wanafunzi wa HOCET.",
            "The teachers and educators who teach and mentor HOCET students.",
        ),
        "image": "img/hero/hero-4.jpg",
        "image_alt": t("Walimu wa HOCET", "HOCET teachers"),
        "intro": {
            "eyebrow": t("Walimu Wetu", "Our Teachers"),
            "heading": t("Watu wanaojenga mustakabali wa wanafunzi", "The people building our students' future"),
            "paragraphs": [
                t(
                    "Walimu wa HOCET huleta elimu bora, ufuatiliaji wa karibu na upendo kwa kila mwanafunzi wa shule yetu.",
                    "HOCET teachers bring quality education, close mentorship and care to every student in our school.",
                )
            ],
            "donate": True,
        },
        "cta": {
            "title": t("Saidia walimu wetu", "Support our teachers"),
            "body": t("Mchango wako unasaidia walimu wetu kuendelea kuwahudumia wanafunzi.", "Your gift helps our teachers keep serving our students."),
            "primary_label": t("Changia HOCET", "Support HOCET"),
            "primary_url": "core:donate",
            "secondary_label": t("Timu Yetu", "Our Team"),
            "secondary_url": "team:list",
        },
    },
    "hero-manage": {
        "title": t("Picha za Hero", "Hero Slides"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t("Picha za kichwa za tovuti zinazotoka kwenye database.", "Homepage hero images stored in the database."),
    },
    "hero-create": {
        "title": t("Ongeza Picha ya Hero", "Add Hero Slide"),
        "eyebrow": t("Picha za Hero", "Hero Slides"),
        "subtitle": t("Pakia picha mpya ya kichwa cha tovuti.", "Upload a new homepage hero image."),
    },
    "hero-edit": {
        "title": t("Hariri Picha ya Hero", "Edit Hero Slide"),
        "eyebrow": t("Picha za Hero", "Hero Slides"),
        "subtitle": t("Badilisha picha au maelezo ya kichwa cha tovuti.", "Change the image or details of the hero slide."),
    },
    "projects-manage": {
        "title": t("Simamia Miradi", "Manage Projects"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t("Ongeza miradi, sasisha kiasi na ubadilishe hali yake.", "Add projects, update amounts and change their status."),
    },
    "projects-create": {
        "title": t("Ongeza Mradi", "Add Project"),
        "eyebrow": t("Simamia Miradi", "Manage Projects"),
        "subtitle": t("Jaza taarifa za mradi mpya.", "Fill in the details for a new project."),
    },
    "projects-edit": {
        "title": t("Hariri Mradi", "Edit Project"),
        "eyebrow": t("Simamia Miradi", "Manage Projects"),
        "subtitle": t("Sasisha taarifa, kiasi na hali ya mradi.", "Update the details, amounts and status of the project."),
    },
    "school-projects-manage": {
        "title": t("Simamia Miradi ya Shule", "Manage School Projects"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t(
            "Ongeza, hariri au sitisha miradi ya wanafunzi wa HOCET Secondary.",
            "Add, edit or suspend projects run by HOCET Secondary students.",
        ),
    },
    "school-projects-create": {
        "title": t("Ongeza Mradi wa Shule", "Add New Project"),
        "eyebrow": t("Simamia Miradi ya Shule", "Manage School Projects"),
        "subtitle": t("Jaza taarifa za mradi mpya wa shule.", "Fill in the details for a new school project."),
    },
    "school-projects-edit": {
        "title": t("Hariri Mradi wa Shule", "Edit School Project"),
        "eyebrow": t("Simamia Miradi ya Shule", "Manage School Projects"),
        "subtitle": t("Sasisha taarifa za mradi wa shule.", "Update the details of the school project."),
    },
    "products-manage": {
        "title": t("Simamia Bidhaa", "Manage Products"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t("Ongeza bidhaa, hariri bei na idadi iliyopo.", "Add products, edit prices and stock levels."),
    },
    "products-create": {
        "title": t("Ongeza Bidhaa", "Add Product"),
        "eyebrow": t("Simamia Bidhaa", "Manage Products"),
        "subtitle": t("Jaza taarifa za bidhaa mpya.", "Fill in the details for a new product."),
    },
    "products-edit": {
        "title": t("Hariri Bidhaa", "Edit Product"),
        "eyebrow": t("Simamia Bidhaa", "Manage Products"),
        "subtitle": t("Sasisha bei, idadi iliyopo na maelezo ya bidhaa.", "Update the price, stock and details of the product."),
    },
    "children-manage": {
        "title": t("Watoto wa Ufadhili", "Sponsored Children"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t("Ongeza watoto na uhariri hadithi zao.", "Add children and edit their stories."),
    },
    "children-create": {
        "title": t("Ongeza Mtoto", "Add Child"),
        "eyebrow": t("Watoto wa Ufadhili", "Sponsored Children"),
        "subtitle": t("Jaza taarifa na hadithi ya mtoto.", "Fill in the details and story of the child."),
    },
    "children-edit": {
        "title": t("Hariri Mtoto", "Edit Child"),
        "eyebrow": t("Watoto wa Ufadhili", "Sponsored Children"),
        "subtitle": t("Sasisha hadithi na taarifa za mtoto.", "Update the story and details of the child."),
    },
    "contacts-manage": {
        "title": t("Ujumbe wa Wadau", "Contact Messages"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t("Ujumbe wote uliotumwa kupitia tovuti.", "All messages submitted through the website."),
    },
    "trash": {
        "title": t("Vipengele Vilivyofutwa", "Trash"),
        "eyebrow": t("Dashibodi", "Dashboard"),
        "subtitle": t("Vipengele vilivyofutwa vinaweza kurejeshwa au kufutwa kabisa hapa.", "Restore deleted items or delete them permanently from here."),
    },
}

from apps.core.site_content import SITE_PAGES as _SITE_PAGES

PAGES.update(_SITE_PAGES)
