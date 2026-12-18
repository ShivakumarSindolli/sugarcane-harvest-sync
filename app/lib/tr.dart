import 'package:flutter/foundation.dart';

final lang = ValueNotifier<String>('kn');

const lg = {'kn': 'ಕ', 'en': 'EN', 'hi': 'हि'};

const ts = <String, Map<String, String>>{
  'app': {'en': 'Cane Sync', 'kn': 'ಕೇನ್ ಸಿಂಕ್', 'hi': 'केन सिंक'},
  'pick_lang': {'en': 'Choose your language', 'kn': 'ಭಾಷೆ ಆಯ್ಕೆಮಾಡಿ', 'hi': 'अपनी भाषा चुनें'},
  'lang_later': {'en': 'You can change the language later from the top bar.', 'kn': 'ನಂತರ ಮೇಲಿನ ಪಟ್ಟಿಯಿಂದ ಭಾಷೆ ಬದಲಾಯಿಸಬಹುದು.', 'hi': 'बाद में ऊपर की पट्टी से भाषा बदल सकते हैं।'},
  'next': {'en': 'Continue', 'kn': 'ಮುಂದುವರಿಸಿ', 'hi': 'आगे बढ़ें'},
  'step': {'en': 'Step {a} of {b}', 'kn': 'ಹಂತ {a} / {b}', 'hi': 'चरण {a} / {b}'},
  'mark': {'en': 'Mark your farm', 'kn': 'ನಿಮ್ಮ ಹೊಲ ಗುರುತಿಸಿ', 'hi': 'अपना खेत चिह्नित करें'},
  'my_loc': {'en': 'My location', 'kn': 'ನನ್ನ ಸ್ಥಳ', 'hi': 'मेरा स्थान'},
  'draw': {'en': 'Draw boundary', 'kn': 'ಗಡಿ ಬರೆಯಿರಿ', 'hi': 'सीमा बनाएँ'},
  'draw_done': {'en': 'Finish shape', 'kn': 'ಆಕಾರ ಮುಗಿಸಿ', 'hi': 'आकार पूरा करें'},
  'draw_undo': {'en': 'Undo point', 'kn': 'ಬಿಂದು ಹಿಂತೆಗೆ', 'hi': 'बिंदु हटाएँ'},
  'tap_field': {'en': 'Fields outlined from Sentinel-2 · tap yours', 'kn': 'ಸೆಂಟಿನೆಲ್-2 ನಿಂದ ಗುರುತಿಸಿದ ಹೊಲಗಳು · ನಿಮ್ಮದನ್ನು ಒತ್ತಿ', 'hi': 'सेंटिनल-2 से बने खेत · अपना चुनें'},
  'tap_points': {'en': 'Tap the corners of your farm', 'kn': 'ನಿಮ್ಮ ಹೊಲದ ಮೂಲೆಗಳನ್ನು ಒತ್ತಿ', 'hi': 'अपने खेत के कोनों पर टैप करें'},
  'zoom_more': {'en': 'Zoom in to see fields', 'kn': 'ಹೊಲಗಳನ್ನು ನೋಡಲು ಹತ್ತಿರ ತನ್ನಿ', 'hi': 'खेत देखने के लिए ज़ूम करें'},
  'sel_field': {'en': 'Selected field', 'kn': 'ಆಯ್ಕೆಮಾಡಿದ ಹೊಲ', 'hi': 'चुना गया खेत'},
  'area_note': {'en': 'Area worked out from the shape', 'kn': 'ಆಕಾರದಿಂದ ವಿಸ್ತೀರ್ಣ ಲೆಕ್ಕ', 'hi': 'आकार से क्षेत्रफल निकाला गया'},
  'this_farm': {'en': 'This is my farm', 'kn': 'ಇದು ನನ್ನ ಹೊಲ', 'hi': 'यह मेरा खेत है'},
  'details': {'en': 'Farm details', 'kn': 'ಹೊಲದ ವಿವರ', 'hi': 'खेत का विवरण'},
  'f_name': {'en': 'Farmer name', 'kn': 'ರೈತರ ಹೆಸರು', 'hi': 'किसान का नाम'},
  'farm_name': {'en': 'Farm name', 'kn': 'ಹೊಲದ ಹೆಸರು', 'hi': 'खेत का नाम'},
  'village': {'en': 'Village', 'kn': 'ಗ್ರಾಮ', 'hi': 'गाँव'},
  'survey': {'en': 'Survey number', 'kn': 'ಸರ್ವೆ ಸಂಖ್ಯೆ', 'hi': 'सर्वे नंबर'},
  'crop': {'en': 'Crop', 'kn': 'ಬೆಳೆ', 'hi': 'फ़सल'},
  'cane': {'en': 'Sugarcane', 'kn': 'ಕಬ್ಬು', 'hi': 'गन्ना'},
  'variety': {'en': 'Variety', 'kn': 'ತಳಿ', 'hi': 'किस्म'},
  'ptype': {'en': 'Crop type', 'kn': 'ಬೆಳೆ ವಿಧ', 'hi': 'फ़सल प्रकार'},
  'plant': {'en': 'Plant crop', 'kn': 'ನಾಟಿ ಬೆಳೆ', 'hi': 'पौधा फ़सल'},
  'ratoon': {'en': 'Ratoon', 'kn': 'ಕೂಳೆ ಬೆಳೆ', 'hi': 'पेड़ी'},
  'pdate': {'en': 'Planting date', 'kn': 'ನಾಟಿ ದಿನಾಂಕ', 'hi': 'बुवाई की तारीख़'},
  'irr': {'en': 'Irrigation', 'kn': 'ನೀರಾವರಿ', 'hi': 'सिंचाई'},
  'canal': {'en': 'Canal', 'kn': 'ಕಾಲುವೆ', 'hi': 'नहर'},
  'bore': {'en': 'Borewell', 'kn': 'ಕೊಳವೆ ಬಾವಿ', 'hi': 'बोरवेल'},
  'rainfed': {'en': 'Rain-fed', 'kn': 'ಮಳೆ ಆಶ್ರಿತ', 'hi': 'बारिश पर निर्भर'},
  'yld': {'en': 'Expected yield, tonnes (optional)', 'kn': 'ನಿರೀಕ್ಷಿತ ಇಳುವರಿ, ಟನ್ (ಐಚ್ಛಿಕ)', 'hi': 'अपेक्षित उपज, टन (वैकल्पिक)'},
  'mill': {'en': 'Mill to supply', 'kn': 'ಪೂರೈಸುವ ಕಾರ್ಖಾನೆ', 'hi': 'आपूर्ति के लिए मिल'},
  'reg_note': {'en': 'Your farm appears on the mill\'s map right away. Its harvest stage is estimated from satellite images and crop age.', 'kn': 'ನಿಮ್ಮ ಹೊಲ ತಕ್ಷಣ ಕಾರ್ಖಾನೆಯ ನಕ್ಷೆಯಲ್ಲಿ ಕಾಣಿಸುತ್ತದೆ. ಕಟಾವು ಹಂತವನ್ನು ಉಪಗ್ರಹ ಚಿತ್ರ ಮತ್ತು ಬೆಳೆ ವಯಸ್ಸಿನಿಂದ ಅಂದಾಜಿಸಲಾಗುತ್ತದೆ.', 'hi': 'आपका खेत तुरंत मिल के नक्शे पर दिखेगा। कटाई की अवस्था उपग्रह चित्रों और फ़सल की आयु से आँकी जाती है।'},
  'register': {'en': 'Register farm', 'kn': 'ಹೊಲ ನೋಂದಾಯಿಸಿ', 'hi': 'खेत दर्ज करें'},
  'need': {'en': 'Please fill this in', 'kn': 'ದಯವಿಟ್ಟು ತುಂಬಿರಿ', 'hi': 'कृपया भरें'},
  'dash': {'en': 'Dashboard', 'kn': 'ಮುಖಪುಟ', 'hi': 'डैशबोर्ड'},
  'alerts': {'en': 'Alerts', 'kn': 'ಸೂಚನೆಗಳು', 'hi': 'सूचनाएँ'},
  'pays': {'en': 'Payments', 'kn': 'ಪಾವತಿಗಳು', 'hi': 'भुगतान'},
  'hello': {'en': 'Namaskara', 'kn': 'ನಮಸ್ಕಾರ', 'hi': 'नमस्कार'},
  'add_farm': {'en': '+ Add a farm', 'kn': '+ ಹೊಲ ಸೇರಿಸಿ', 'hi': '+ खेत जोड़ें'},
  'stage': {'en': 'Harvest stage', 'kn': 'ಕಟಾವು ಹಂತ', 'hi': 'कटाई की अवस्था'},
  'Not ready': {'en': 'Not ready', 'kn': 'ಸಿದ್ಧವಿಲ್ಲ', 'hi': 'तैयार नहीं'},
  'Approaching': {'en': 'Approaching', 'kn': 'ಸಿದ್ಧವಾಗುತ್ತಿದೆ', 'hi': 'तैयार होने वाला'},
  'Ready': {'en': 'Ready', 'kn': 'ಸಿದ್ಧ', 'hi': 'तैयार'},
  'Over-mature': {'en': 'Over-mature', 'kn': 'ಅತಿ ಪಕ್ವ', 'hi': 'अधिक पका'},
  'm_Not ready': {'en': 'Your cane is still growing. Ready in about {d} days.', 'kn': 'ನಿಮ್ಮ ಕಬ್ಬು ಇನ್ನೂ ಬೆಳೆಯುತ್ತಿದೆ. ಸುಮಾರು {d} ದಿನಗಳಲ್ಲಿ ಸಿದ್ಧ.', 'hi': 'आपका गन्ना अभी बढ़ रहा है। लगभग {d} दिन में तैयार।'},
  'm_Approaching': {'en': 'Almost ready. Expect a cutting date in about {d} days.', 'kn': 'ಬಹುತೇಕ ಸಿದ್ಧ. ಸುಮಾರು {d} ದಿನಗಳಲ್ಲಿ ಕಟಾವು ದಿನಾಂಕ.', 'hi': 'लगभग तैयार। करीब {d} दिन में कटाई की तारीख़।'},
  'm_Ready': {'en': 'Your cane is ready to harvest.', 'kn': 'ನಿಮ್ಮ ಕಬ್ಬು ಕಟಾವಿಗೆ ಸಿದ್ಧವಾಗಿದೆ.', 'hi': 'आपका गन्ना कटाई के लिए तैयार है।'},
  'm_Over-mature': {'en': 'Harvest soon. Sugar content is starting to drop.', 'kn': 'ಬೇಗ ಕಟಾವು ಮಾಡಿ. ಸಕ್ಕರೆ ಅಂಶ ಕಡಿಮೆಯಾಗುತ್ತಿದೆ.', 'hi': 'जल्दी कटाई करें। चीनी की मात्रा घटने लगी है।'},
  'tr_rising': {'en': 'Greenness is rising: the cane is still growing.', 'kn': 'ಹಸಿರು ಹೆಚ್ಚುತ್ತಿದೆ: ಕಬ್ಬು ಇನ್ನೂ ಬೆಳೆಯುತ್ತಿದೆ.', 'hi': 'हरियाली बढ़ रही है: गन्ना अभी बढ़ रहा है।'},
  'tr_level': {'en': 'Greenness has levelled off: the cane is ripening.', 'kn': 'ಹಸಿರು ಸ್ಥಿರವಾಗಿದೆ: ಕಬ್ಬು ಪಕ್ವವಾಗುತ್ತಿದೆ.', 'hi': 'हरियाली स्थिर है: गन्ना पक रहा है।'},
  'tr_falling': {'en': 'Greenness is falling: the cane is ripe.', 'kn': 'ಹಸಿರು ಕಡಿಮೆಯಾಗುತ್ತಿದೆ: ಕಬ್ಬು ಪಕ್ವವಾಗಿದೆ.', 'hi': 'हरियाली घट रही है: गन्ना पक गया है।'},
  'tr_none': {'en': 'Not enough satellite images for this farm yet. The stage comes from crop age.', 'kn': 'ಈ ಹೊಲಕ್ಕೆ ಇನ್ನೂ ಸಾಕಷ್ಟು ಉಪಗ್ರಹ ಚಿತ್ರಗಳಿಲ್ಲ. ಹಂತವನ್ನು ಬೆಳೆ ವಯಸ್ಸಿನಿಂದ ಅಂದಾಜಿಸಲಾಗಿದೆ.', 'hi': 'इस खेत के पर्याप्त उपग्रह चित्र अभी नहीं हैं। अवस्था फ़सल की आयु से है।'},
  'sat': {'en': 'Sentinel-2', 'kn': 'ಸೆಂಟಿನೆಲ್-2', 'hi': 'सेंटिनल-2'},
  'cut_date': {'en': 'Cutting date from the mill', 'kn': 'ಕಾರ್ಖಾನೆಯಿಂದ ಕಟಾವು ದಿನಾಂಕ', 'hi': 'मिल से कटाई की तारीख़'},
  'prop_txt': {'en': '{m} proposes cutting {f} on this date.', 'kn': '{m} ಈ ದಿನಾಂಕದಂದು {f} ಕಟಾವು ಪ್ರಸ್ತಾಪಿಸಿದೆ.', 'hi': '{m} इस तारीख़ को {f} की कटाई प्रस्तावित करती है।'},
  'vehicles': {'en': 'Vehicles', 'kn': 'ವಾಹನಗಳು', 'hi': 'वाहन'},
  'rounds': {'en': 'Rounds each', 'kn': 'ಪ್ರತಿ ವಾಹನ ಸುತ್ತು', 'hi': 'हर वाहन चक्कर'},
  'cane_day': {'en': 'Cane taken', 'kn': 'ಸಾಗಿಸುವ ಕಬ್ಬು', 'hi': 'ले जाया गन्ना'},
  'v_tr': {'en': '{n} tractors', 'kn': '{n} ಟ್ರ್ಯಾಕ್ಟರ್', 'hi': '{n} ट्रैक्टर'},
  'v_tk': {'en': '{n} trucks', 'kn': '{n} ಲಾರಿ', 'hi': '{n} ट्रक'},
  'more_days': {'en': 'Your farm is cut over {n} days. The mill sends a proposal for each day.', 'kn': 'ನಿಮ್ಮ ಹೊಲ {n} ದಿನಗಳಲ್ಲಿ ಕಟಾವಾಗುತ್ತದೆ. ಕಾರ್ಖಾನೆ ಪ್ರತಿ ದಿನಕ್ಕೂ ಪ್ರಸ್ತಾವನೆ ಕಳುಹಿಸುತ್ತದೆ.', 'hi': 'आपका खेत {n} दिनों में कटेगा। मिल हर दिन के लिए प्रस्ताव भेजेगी।'},
  'accept': {'en': 'Accept', 'kn': 'ಒಪ್ಪಿಕೊಳ್ಳಿ', 'hi': 'स्वीकार'},
  'reject': {'en': 'Reject', 'kn': 'ನಿರಾಕರಿಸಿ', 'hi': 'अस्वीकार'},
  'accepted': {'en': 'You accepted this date.', 'kn': 'ನೀವು ಈ ದಿನಾಂಕ ಒಪ್ಪಿದ್ದೀರಿ.', 'hi': 'आपने यह तारीख़ स्वीकार की।'},
  'no_prop': {'en': 'No new date proposed right now.', 'kn': 'ಸದ್ಯಕ್ಕೆ ಹೊಸ ದಿನಾಂಕ ಇಲ್ಲ.', 'hi': 'अभी कोई नई तारीख़ नहीं।'},
  'queue': {'en': 'Queue', 'kn': 'ಸಾಲು', 'hi': 'कतार'},
  'of_n': {'en': 'of {n}', 'kn': '{n} ರಲ್ಲಿ', 'hi': '{n} में से'},
  'waiting': {'en': 'Waiting', 'kn': 'ಕಾಯುವಿಕೆ', 'hi': 'इंतज़ार'},
  'since_ready': {'en': 'since ready', 'kn': 'ಸಿದ್ಧವಾದಾಗಿನಿಂದ', 'hi': 'तैयार होने से'},
  'expected': {'en': 'Expected', 'kn': 'ನಿರೀಕ್ಷಿತ', 'hi': 'अपेक्षित'},
  'in_plan': {'en': 'in the plan', 'kn': 'ಯೋಜನೆಯಲ್ಲಿ', 'hi': 'योजना में'},
  'estimate': {'en': 'estimate', 'kn': 'ಅಂದಾಜು', 'hi': 'अनुमान'},
  'n_days': {'en': '{n} days', 'kn': '{n} ದಿನ', 'hi': '{n} दिन'},
  'track': {'en': 'Tracking', 'kn': 'ಮಾಹಿತಿ', 'hi': 'ट्रैकिंग'},
  'k_sched': {'en': 'Scheduled', 'kn': 'ಯೋಜಿತ', 'hi': 'तय'},
  'k_gang': {'en': 'Gang assigned', 'kn': 'ತಂಡ ನಿಗದಿ', 'hi': 'टोली तय'},
  'k_cut': {'en': 'Cutting', 'kn': 'ಕಟಾವು', 'hi': 'कटाई'},
  'k_weighed': {'en': 'Weighed at the mill', 'kn': 'ಕಾರ್ಖಾನೆಯಲ್ಲಿ ತೂಕ', 'hi': 'मिल पर तौला गया'},
  'k_paid': {'en': 'Paid', 'kn': 'ಪಾವತಿಸಲಾಗಿದೆ', 'hi': 'भुगतान हुआ'},
  'farm_info': {'en': 'Farm info', 'kn': 'ಹೊಲದ ಮಾಹಿತಿ', 'hi': 'खेत की जानकारी'},
  'months': {'en': '{n} months', 'kn': '{n} ತಿಂಗಳು', 'hi': '{n} महीने'},
  'planted': {'en': 'planted', 'kn': 'ನಾಟಿ', 'hi': 'बोया'},
  'report': {'en': 'Report a problem', 'kn': 'ಸಮಸ್ಯೆ ತಿಳಿಸಿ', 'hi': 'समस्या बताएँ'},
  'cat_delay': {'en': 'Cutting delay', 'kn': 'ಕಟಾವು ವಿಳಂಬ', 'hi': 'कटाई में देरी'},
  'cat_payment': {'en': 'Payment', 'kn': 'ಪಾವತಿ', 'hi': 'भुगतान'},
  'cat_weighing': {'en': 'Weighing', 'kn': 'ತೂಕ', 'hi': 'तौल'},
  'cat_gang': {'en': 'Gang', 'kn': 'ತಂಡ', 'hi': 'टोली'},
  'cat_other': {'en': 'Other', 'kn': 'ಇತರೆ', 'hi': 'अन्य'},
  'describe': {'en': 'Describe the problem', 'kn': 'ಸಮಸ್ಯೆ ವಿವರಿಸಿ', 'hi': 'समस्या लिखें'},
  'cancel': {'en': 'Cancel', 'kn': 'ರದ್ದು', 'hi': 'रद्द करें'},
  'send': {'en': 'Send', 'kn': 'ಕಳುಹಿಸಿ', 'hi': 'भेजें'},
  'sent': {'en': 'Complaint #{id} sent', 'kn': 'ದೂರು #{id} ಕಳುಹಿಸಲಾಗಿದೆ', 'hi': 'शिकायत #{id} भेजी गई'},
  'error': {'en': 'Could not reach the server', 'kn': 'ಸರ್ವರ್ ಸಂಪರ್ಕವಾಗಲಿಲ್ಲ', 'hi': 'सर्वर से संपर्क नहीं हुआ'},
  'retry': {'en': 'Try again', 'kn': 'ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ', 'hi': 'फिर से कोशिश करें'},
  'new_n': {'en': '{n} new', 'kn': '{n} ಹೊಸ', 'hi': '{n} नई'},
  'no_alerts': {'en': 'No alerts yet', 'kn': 'ಇನ್ನೂ ಸೂಚನೆಗಳಿಲ್ಲ', 'hi': 'अभी कोई सूचना नहीं'},
  'a_prop': {'en': 'New cutting date: {d}', 'kn': 'ಹೊಸ ಕಟಾವು ದಿನಾಂಕ: {d}', 'hi': 'नई कटाई तारीख़: {d}'},
  'b_prop': {'en': 'The mill proposes cutting {f} on {d}. Accept or reject on the Dashboard.', 'kn': '{d} ರಂದು {f} ಕಟಾವು ಮಾಡಲು ಕಾರ್ಖಾನೆ ಪ್ರಸ್ತಾಪಿಸಿದೆ. ಮುಖಪುಟದಲ್ಲಿ ಒಪ್ಪಿ ಅಥವಾ ನಿರಾಕರಿಸಿ.', 'hi': 'मिल {d} को {f} की कटाई प्रस्तावित करती है। डैशबोर्ड पर स्वीकार या अस्वीकार करें।'},
  'a_ok': {'en': 'Date confirmed', 'kn': 'ದಿನಾಂಕ ಖಚಿತ', 'hi': 'तारीख़ पक्की'},
  'b_ok': {'en': 'Cutting of {f} confirmed for {d}.', 'kn': '{f} ಕಟಾವು {d} ರಂದು ಖಚಿತವಾಗಿದೆ.', 'hi': '{f} की कटाई {d} को पक्की हुई।'},
  'a_no': {'en': 'Date rejected', 'kn': 'ದಿನಾಂಕ ನಿರಾಕರಿಸಲಾಗಿದೆ', 'hi': 'तारीख़ अस्वीकार'},
  'b_no': {'en': 'The mill will suggest another date for {f}.', 'kn': '{f} ಗೆ ಕಾರ್ಖಾನೆ ಬೇರೆ ದಿನಾಂಕ ಸೂಚಿಸುತ್ತದೆ.', 'hi': 'मिल {f} के लिए दूसरी तारीख़ सुझाएगी।'},
  'a_moved': {'en': 'Plan updated', 'kn': 'ಯೋಜನೆ ಬದಲಾಗಿದೆ', 'hi': 'योजना बदली'},
  'b_moved': {'en': 'Cutting of {f} moved from {o} to {d}.', 'kn': '{f} ಕಟಾವು {o} ರಿಂದ {d} ಕ್ಕೆ ಬದಲಾಗಿದೆ.', 'hi': '{f} की कटाई {o} से {d} पर बदली।'},
  'a_mill': {'en': 'Mill pause', 'kn': 'ಕಾರ್ಖಾನೆ ವಿರಾಮ', 'hi': 'मिल रुकी'},
  'b_mill': {'en': 'The mill stopped or slowed crushing. {f} moved from {o} to {d}.', 'kn': 'ಕಾರ್ಖಾನೆ ನುರಿಯುವಿಕೆ ನಿಲ್ಲಿಸಿದೆ ಅಥವಾ ಕಡಿಮೆ ಮಾಡಿದೆ. {f} {o} ರಿಂದ {d} ಕ್ಕೆ ಬದಲಾಗಿದೆ.', 'hi': 'मिल ने पेराई रोकी या धीमी की। {f} {o} से {d} पर बदला।'},
  'a_rain': {'en': 'Rain pause in {v}', 'kn': '{v} ನಲ್ಲಿ ಮಳೆ ವಿರಾಮ', 'hi': '{v} में बारिश से रोक'},
  'b_rain': {'en': 'Cutting paused for rain. {f} moved from {o} to {d}.', 'kn': 'ಮಳೆಯಿಂದ ಕಟಾವು ನಿಲ್ಲಿಸಲಾಗಿದೆ. {f} {o} ರಿಂದ {d} ಕ್ಕೆ ಬದಲಾಗಿದೆ.', 'hi': 'बारिश से कटाई रुकी। {f} {o} से {d} पर बदला।'},
  'a_gang': {'en': 'Gang assigned', 'kn': 'ತಂಡ ನಿಗದಿ', 'hi': 'टोली तय'},
  'b_gang': {'en': 'Gang {g} ({l}) will cut {f} on {d}, starting 06:00.', 'kn': 'ತಂಡ {g} ({l}) {d} ರಂದು ಬೆಳಿಗ್ಗೆ 06:00 ರಿಂದ {f} ಕಟಾವು ಮಾಡುತ್ತದೆ.', 'hi': 'टोली {g} ({l}) {d} को सुबह 06:00 से {f} की कटाई करेगी।'},
  'a_ready': {'en': 'Your cane is ready', 'kn': 'ನಿಮ್ಮ ಕಬ್ಬು ಸಿದ್ಧ', 'hi': 'आपका गन्ना तैयार है'},
  'b_ready': {'en': 'Satellite images show {f} has reached the Ready stage.', 'kn': 'ಉಪಗ್ರಹ ಚಿತ್ರಗಳ ಪ್ರಕಾರ {f} ಸಿದ್ಧ ಹಂತ ತಲುಪಿದೆ.', 'hi': 'उपग्रह चित्रों के अनुसार {f} तैयार अवस्था में है।'},
  'a_wb': {'en': 'Weighed at the mill', 'kn': 'ಕಾರ್ಖಾನೆಯಲ್ಲಿ ತೂಕ', 'hi': 'मिल पर तौला गया'},
  'b_wb': {'en': '{t} t from {f} weighed.', 'kn': '{f} ನಿಂದ {t} ಟನ್ ತೂಕವಾಗಿದೆ.', 'hi': '{f} से {t} टन तौला गया।'},
  'a_paid': {'en': 'Payment made', 'kn': 'ಪಾವತಿ ಆಗಿದೆ', 'hi': 'भुगतान हुआ'},
  'b_paid': {'en': '₹{a} paid for {f}.', 'kn': '{f} ಗೆ ₹{a} ಪಾವತಿಸಲಾಗಿದೆ.', 'hi': '{f} के लिए ₹{a} का भुगतान हुआ।'},
  'a_mem': {'en': 'Membership confirmed', 'kn': 'ಸದಸ್ಯತ್ವ ಖಚಿತ', 'hi': 'सदस्यता पक्की'},
  'b_mem': {'en': 'You are a member of {m}. Receipt saved in Payments.', 'kn': 'ನೀವು {m} ಸದಸ್ಯರಾಗಿದ್ದೀರಿ. ರಸೀದಿ ಪಾವತಿಗಳಲ್ಲಿ ಇದೆ.', 'hi': 'आप {m} के सदस्य हैं। रसीद भुगतान में है।'},
  'a_griev': {'en': 'Complaint received', 'kn': 'ದೂರು ಸ್ವೀಕರಿಸಲಾಗಿದೆ', 'hi': 'शिकायत मिली'},
  'b_griev': {'en': 'Complaint #{id} received. The Cane Commissioner\'s office can see it.', 'kn': 'ದೂರು #{id} ಸ್ವೀಕರಿಸಲಾಗಿದೆ. ಕಬ್ಬು ಆಯುಕ್ತರ ಕಚೇರಿ ಇದನ್ನು ನೋಡಬಹುದು.', 'hi': 'शिकायत #{id} मिली। गन्ना आयुक्त कार्यालय इसे देख सकता है।'},
  'a_reply': {'en': 'Reply to your complaint', 'kn': 'ನಿಮ್ಮ ದೂರಿಗೆ ಉತ್ತರ', 'hi': 'आपकी शिकायत का जवाब'},
  'b_reply': {'en': '#{id}: {x}', 'kn': '#{id}: {x}', 'hi': '#{id}: {x}'},
  'after': {'en': 'after the 15-day plan', 'kn': '15 ದಿನಗಳ ಯೋಜನೆಯ ನಂತರ', 'hi': '15 दिन की योजना के बाद'},
  'your_mem': {'en': 'Your membership', 'kn': 'ನಿಮ್ಮ ಸದಸ್ಯತ್ವ', 'hi': 'आपकी सदस्यता'},
  'member': {'en': 'Member', 'kn': 'ಸದಸ್ಯ', 'hi': 'सदस्य'},
  'mem_since': {'en': 'Member since {d} · ₹{a} paid', 'kn': '{d} ರಿಂದ ಸದಸ್ಯ · ₹{a} ಪಾವತಿ', 'hi': '{d} से सदस्य · ₹{a} भुगतान'},
  'receipt': {'en': 'Receipt: {r}', 'kn': 'ರಸೀದಿ: {r}', 'hi': 'रसीद: {r}'},
  'no_mem': {'en': 'You are not a member of any mill yet.', 'kn': 'ನೀವು ಇನ್ನೂ ಯಾವುದೇ ಕಾರ್ಖಾನೆಯ ಸದಸ್ಯರಲ್ಲ.', 'hi': 'आप अभी किसी मिल के सदस्य नहीं हैं।'},
  'factories': {'en': 'Factories', 'kn': 'ಕಾರ್ಖಾನೆಗಳು', 'hi': 'मिलें'},
  'km_away': {'en': '{k} km from your farm', 'kn': 'ನಿಮ್ಮ ಹೊಲದಿಂದ {k} ಕಿಮೀ', 'hi': 'आपके खेत से {k} किमी'},
  'is_member': {'en': 'You are a member', 'kn': 'ನೀವು ಸದಸ್ಯರು', 'hi': 'आप सदस्य हैं'},
  'pay_join': {'en': 'Pay ₹{a} and join', 'kn': '₹{a} ಪಾವತಿಸಿ ಸೇರಿ', 'hi': '₹{a} देकर जुड़ें'},
  'pay_note': {'en': 'Pay by UPI, card or net banking. Membership starts as soon as the payment goes through.', 'kn': 'UPI, ಕಾರ್ಡ್ ಅಥವಾ ನೆಟ್ ಬ್ಯಾಂಕಿಂಗ್ ಮೂಲಕ ಪಾವತಿಸಿ. ಪಾವತಿಯಾದ ತಕ್ಷಣ ಸದಸ್ಯತ್ವ ಆರಂಭ.', 'hi': 'UPI, कार्ड या नेट बैंकिंग से भुगतान करें। भुगतान होते ही सदस्यता शुरू।'},
  'pay_off': {'en': 'Payments are not set up on the server yet.', 'kn': 'ಸರ್ವರ್‌ನಲ್ಲಿ ಇನ್ನೂ ಪಾವತಿ ವ್ಯವಸ್ಥೆ ಇಲ್ಲ.', 'hi': 'सर्वर पर भुगतान अभी चालू नहीं है।'},
  'pay_fail': {'en': 'Payment did not go through', 'kn': 'ಪಾವತಿ ಆಗಲಿಲ್ಲ', 'hi': 'भुगतान नहीं हुआ'},
  'cane_pays': {'en': 'Cane payments from the mill', 'kn': 'ಕಾರ್ಖಾನೆಯಿಂದ ಕಬ್ಬಿನ ಪಾವತಿ', 'hi': 'मिल से गन्ने का भुगतान'},
  'p_sched': {'en': 'Scheduled', 'kn': 'ಯೋಜಿತ', 'hi': 'तय'},
  'p_paid': {'en': 'Paid', 'kn': 'ಪಾವತಿ', 'hi': 'भुगतान'},
  'p_due': {'en': 'Due', 'kn': 'ಬಾಕಿ', 'hi': 'देय'},
  'p_over': {'en': 'Overdue', 'kn': 'ಅವಧಿ ಮೀರಿದೆ', 'hi': 'समय से ज़्यादा'},
  'up_line': {'en': 'Cutting {d} · about {t} t', 'kn': '{d} ಕಟಾವು · ಸುಮಾರು {t} ಟನ್', 'hi': '{d} कटाई · लगभग {t} टन'},
  'est_amt': {'en': 'Estimated ₹{a} · due {n} days after cutting', 'kn': 'ಅಂದಾಜು ₹{a} · ಕಟಾವಿನ {n} ದಿನದೊಳಗೆ', 'hi': 'अनुमान ₹{a} · कटाई के {n} दिन बाद देय'},
  'wb_line': {'en': 'Weighed {d} · {t} t', 'kn': '{d} ತೂಕ · {t} ಟನ್', 'hi': '{d} तौला · {t} टन'},
  'amt_line': {'en': '₹{a} · due {d}', 'kn': '₹{a} · ಬಾಕಿ {d}', 'hi': '₹{a} · देय {d}'},
  'amt_paid': {'en': '₹{a} · paid {d}', 'kn': '₹{a} · ಪಾವತಿ {d}', 'hi': '₹{a} · भुगतान {d}'},
  'no_pays': {'en': 'No cane payments yet', 'kn': 'ಇನ್ನೂ ಕಬ್ಬಿನ ಪಾವತಿ ಇಲ್ಲ', 'hi': 'अभी गन्ने का भुगतान नहीं'},
};

String t(String k, [Map<String, Object?>? a]) {
  var s = ts[k]?[lang.value] ?? ts[k]?['en'] ?? k;
  a?.forEach((x, v) => s = s.replaceAll('{$x}', '${v ?? ''}'));
  return s;
}

const mn = {
  'en': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
  'kn': ['ಜನ', 'ಫೆಬ್ರ', 'ಮಾರ್ಚ್', 'ಏಪ್ರಿ', 'ಮೇ', 'ಜೂನ್', 'ಜುಲೈ', 'ಆಗ', 'ಸೆಪ್ಟೆಂ', 'ಅಕ್ಟೋ', 'ನವೆಂ', 'ಡಿಸೆಂ'],
  'hi': ['जन', 'फ़र', 'मार्च', 'अप्रै', 'मई', 'जून', 'जुला', 'अग', 'सितं', 'अक्टू', 'नवं', 'दिसं'],
};

String dd(String? s) {
  if (s == null || s.isEmpty) return '—';
  final d = DateTime.tryParse(s);
  if (d == null) return s;
  return '${d.day} ${mn[lang.value]![d.month - 1]}';
}

String rs(num? x) {
  if (x == null) return '—';
  final s = x.round().toString();
  if (s.length <= 3) return s;
  final l = s.substring(s.length - 3);
  var h = s.substring(0, s.length - 3);
  final p = <String>[];
  while (h.length > 2) {
    p.insert(0, h.substring(h.length - 2));
    h = h.substring(0, h.length - 2);
  }
  if (h.isNotEmpty) p.insert(0, h);
  return '${p.join(',')},$l';
}
