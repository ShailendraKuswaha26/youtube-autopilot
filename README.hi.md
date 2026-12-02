<div align="center">

# 🎬 YouTube Autopilot (हिंदी गाइड)

**आइडिया → स्क्रिप्ट → AI आवाज़ → कैप्शन → FFmpeg एडिट → थंबनेल → SEO → अपलोड-रेडी। Claude के लिए एक पूरा प्लगइन।**

बिल्कुल मुफ़्त · आपके कंप्यूटर पर चलता है · Shorts + Long वीडियो · हिंदी, कन्नड़, मराठी, तमिल, तेलुगु, बंगाली और 90+ भाषाएँ

[English README](README.md) · [Releases](../../releases) · [Issues](../../issues)

![demo](docs/demo.gif)

</div>

## यह क्या करता है?

Claude से बस कहें *"3 सुबह की आदतों पर 45 सेकंड का हिंदी Short बनाओ"* या अपनी कोई रॉ रिकॉर्डिंग दें। यह पूरा प्रोडक्शन अपने आप चलाकर `ready_to_upload/` फ़ोल्डर में तैयार फ़ाइलें दे देता है:

- 📝 **Script (`yt-script`)**: हुक के विकल्प, रिटेंशन स्क्रिप्ट, और शॉट लिस्ट
- 🎙️ **Voiceover (`yt-voiceover`)**: मुफ़्त AI आवाज़ (`edge-tts`), ऑफ़लाइन `kokoro`, या ElevenLabs — हिंदी, कन्नड़, मराठी, तमिल, तेलुगु, बंगाली आदि
- 💬 **Captions (`yt-captions`)**: Whisper वर्ड-लेवल टाइमिंग → *pop* / *karaoke* / *classic* बर्न्ड-इन कैप्शन + `.srt` (Devanagari/HarfBuzz सपोर्ट के साथ)
- ✂️ **Editing (`yt-edit`)**: साइलेंस और फ़िलर वर्ड हटाना, 16:9→9:16 रीफ़्रेम, ऑटो-डक म्यूज़िक/एम्बिएंट पैड, `xfade` ट्रांज़िशन और जब `assets/` खाली हो तो अपने आप मोशन कार्ड बनाना
- 🎞️ **Stock Media (`yt-stock-media`)**: Pexels, Pixabay या बिना किसी API Key के Wikimedia Commons से फ़्री B-roll
- 🖼️ **Thumbnails (`yt-thumbnail`)**: 4 A/B टेस्ट वेरिएंट्स (1280×720, 2 MB से कम)
- ✅ **QA (`yt-qa`)**: अपलोड से पहले रेज़ोल्यूशन, `-16 LUFS` लाउडनेस, ब्लैक फ़्रेम और थंबनेल जांच
- 📱 **Shorts Clipper (`yt-shorts-clipper`)**: लंबे पॉडकास्ट/वीडियो से वायरल वर्टिकल Shorts निकालें
- 🚀 **Upload (`yt-upload`)**: YouTube Data API से प्राइवेट/शेड्यूल्ड अपलोड

## इंस्टॉल कैसे करें

**Claude Code:**
```text
/plugin marketplace add preetamvr1595/youtube-autopilot
/plugin install youtube-autopilot@youtube-autopilot
```

**Claude Desktop / Cowork:** [Releases](../../releases) से `youtube-autopilot.zip` डाउनलोड करें, प्लगइन के रूप में जोड़ें और अपना लोकल फ़ोल्डर चुनें *(सीधे `claude.ai` वेब चैट के बजाय Claude Code या Cowork उपयोग करें)*।

**एक बार इंस्टॉल करें:**
```bash
pip install pillow faster-whisper edge-tts   # + FFmpeg: https://ffmpeg.org/download.html
```

## हिंदी Short का उदाहरण

```bash
python scripts/autopilot.py new mera-short --format shorts --lang hi
# mera-short/script.txt में अपनी हिंदी स्क्रिप्ट लिखें (assets/ खाली भी छोड़ सकते हैं)
python scripts/autopilot.py build mera-short
```

आउटपुट `mera-short/ready_to_upload/` फ़ोल्डर में मिलेगा।

## लाइसेंस
MIT — Preetham V R
