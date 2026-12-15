# Platform features and format specs for Instagram Reels, YouTube Shorts and TikTok (2025–2026)

Research date: 2026-12-15. The use case is a clinic in Uzbekistan that publishes vertical animated Shorts rendered with Remotion at 1080x1920 (and 2160x3840) to Instagram, YouTube and possibly Telegram. Official sources are preferred. Third-party and single-source claims are marked.

## Specs: length, resolution, frame rate, bitrate, formats, covers, safe zones, 3:4 grid crop

### Takeaway
The safe common master is a 9:16 MP4 (H.264) at 1080x1920 and 30 fps, with key text kept in a central "safe box". Instagram has no 4K benefit: third-party guides say it downsizes to 1080p. YouTube accepts 4K, with an official recommended bitrate of 35–45 Mbps. Reels and Shorts both now run up to 3 minutes. Covers must survive Instagram's 3:4 (1080x1440) grid crop. None of the three platforms publishes official pixel safe zones for organic posts, so every pixel figure below is a third-party measurement.

### Cited Findings
**Length**
- Instagram Reels: the maximum went from 90 seconds to 3 minutes. Adam Mosseri announced it in January 2025 (reported 20–21 Jan 2025). Instagram had tested a 10-minute limit and dropped it. — [Business Today](https://www.businesstoday.in/technology/news/story/instagram-head-announces-big-changes-3-minute-reels-and-new-look-for-profile-grid-461527-2025-01-21); [MacMagazine, 2025-01-20](https://macmagazine.com.br/post/2025/01/20/instagram-ganha-reels-de-ate-3-minutos-e-grade-de-posts-retangulares/); [Planoly](https://planoly.com/blog/instagram-updates-jan-2025)
- YouTube Shorts: from **15 October 2024**, square or vertical uploads of up to 3 minutes count as Shorts (the old limit was 60 seconds). This was announced on 3 Oct 2024. — [YouTube Blog](https://blog.youtube/news-and-events/tall-updates-coming-to-shorts/); [YouTube Help: three-minute Shorts](https://support.google.com/youtube/answer/15424877?hl=en); [TechCrunch 2024-10-03](https://techcrunch.com/2024/10/03/youtube-takes-on-tiktok-with-longer-shorts-templates-trends-and-more)
- TikTok: third-party guides give 10 minutes for most in-app uploads and 60 minutes for some accounts. I found no official TikTok page to confirm this. — [ScreenSnap](https://www.screensnap.pro/blog/tiktok-video-size-guide); [SocialRails](https://socialrails.com/sizes/tiktok/video)

**Resolution, frame rate and bitrate**
- Instagram (official help): Reels need at least 30 fps and at least 720 px resolution. The aspect ratio can be anything from 1.91:1 to 9:16. — [Instagram Help: Reels Resolution and Size](https://help.instagram.com/1038071743007909)
- Instagram and 4K: third-party guides say Instagram "is yet to support 4K" and downsizes uploads to 1080p during processing. — [InfluencerMarketingHub](https://influencermarketinghub.com/instagram-video-size/); [Hootsuite](https://blog.hootsuite.com/instagram-video-size/)
- YouTube (official): recommended SDR bitrate is about 8 Mbps for 1080p and 35–45 Mbps for 2160p (4K) at standard frame rates. YouTube sets no bitrate limit and recommends VBR with 4:2:0 chroma. Upload at the frame rate the video was recorded at. — [YouTube Help: recommended upload encoding settings](https://support.google.com/youtube/answer/1722171?hl=en)
- YouTube Shorts: 2160x3840 is supported but not required, and 1080x1920 is the usual target (third-party). — [vidIQ 2026 guide](https://vidiq.com/blog/post/youtube-shorts-vertical-video); [Adobe](https://www.adobe.com/in/creativecloud/roc/blog/video/youtube-shorts-size-resolution-aspect-ratio-guide.html)
- TikTok: 1080x1920 at 9:16 is the target. Ad specs give 540x960 as the minimum, MP4 or MOV, under 500 MB (third-party). One guide cites in-app upload caps of about 287 MB on iOS and 72 MB on Android. — [manypixels](https://www.manypixels.co/blog/social-media-design/tiktok-ad-specs); [Hopper HQ](https://www.hopperhq.com/blog/tiktok-dimensions/)

**Covers and the Instagram 3:4 grid**
- In January 2025 Instagram replaced the square profile grid with a **3:4 vertical grid**. Mosseri: "The vast majority of what is uploaded to Instagram today is vertical." Users can crop or zoom the thumbnail, or fit the post without cropping, which adds borders. — [Yahoo/TechCrunch syndication](https://ca.news.yahoo.com/instagram-swoops-in-with-3-minute-reels-and-rectangular-profile-grids-as-the-tiktok-ban-gets-real-201316339.html); [Business Today](https://www.businesstoday.in/technology/news/story/instagram-head-announces-big-changes-3-minute-reels-and-new-look-for-profile-grid-461527-2025-01-21)
- When a 1080x1920 cover is cropped to the 1080x1440 grid, about 240 px are lost at the top and about 240 px at the bottom. One guide recommends keeping cover text roughly between y≈285 and y≈1250 px (third-party). — [Hopper HQ: Reel size 2026](https://www.hopperhq.com/blog/instagram-reel-size/); [SocialBu](https://socialbu.com/blog/?p=26562)
- YouTube Shorts custom thumbnails: one source says these began rolling out **25 July 2026**, limited to YPP channels on desktop and with no A/B testing. It also notes that most Shorts views come from the feed, where no thumbnail shows. I found no official YouTube confirmation. — [PPC Land](https://ppc.land/youtubes-video-tests-will-give-creators-seven-days-to-pick-a-winning-cut/)

**UI safe zones (pixels on 1080x1920; none of these are official)**
- Instagram Reels: Meta's Business Help gives qualitative guidance only ("keep the top, bottom and sides free of key elements"). The most common third-party figures are about **14% top (~270 px), 35% bottom (~670 px) and 6% on each side (~65 px)**. Ads with disclaimers need the bottom 40% clear. Other tools suggest a smaller zone of ~250 px top and ~320–340 px bottom. — [Lilach Bullock](https://www.lilachbullock.com/instagram-reels-safe-zone/); [Socialync](https://www.socialync.io/tools/safe-zones/instagram-reels); [Hopper HQ](https://www.hopperhq.com/blog/instagram-reel-size/)
- YouTube Shorts: the figures conflict. One guide gives about 180 px top and 390 px bottom (≈900x1350 safe area). Another gives about 210 px top and 270 px bottom. A third notes that YouTube publishes no safe zone and advises keeping clear of the right edge (action buttons) and the bottom fifth. — [vidIQ](https://vidiq.com/blog/post/youtube-shorts-vertical-video); [Hopper HQ](https://www.hopperhq.com/blog/youtube-shorts-dimensions/?amp=1); [compresto](https://compresto.app/blog/youtube-shorts-size)
- TikTok: measured from TikTok's own In-Feed ad template, the safe area is **120 px on each side, below 240 px from the top and above 660 px from the bottom**. Other guides give 120–150 px top and 250–480 px bottom. — [manypixels (template-measured)](https://www.manypixels.co/blog/social-media-design/tiktok-ad-specs); [ScreenSnap](https://www.screensnap.pro/blog/tiktok-video-size-guide); [SocialRails](https://socialrails.com/sizes/tiktok/video)

### Inferences
- One master safe box that works on all three platforms: x 120–960 px, y ~270–1250 px on 1080x1920. That is the strictest of the figures above: TikTok's sides, Instagram's top, and the bottom kept clear of Instagram's 670 px band. It also fits inside Instagram's 3:4 cover crop (y 240–1680). At 2160x3840, double every number.
- Rendering at 2160x3840 only pays off on YouTube. For Instagram (and probably Telegram) a 1080x1920 file avoids an extra transcode. Use about 8–16 Mbps for 1080p and 35–45 Mbps for the 4K YouTube master.
- Keep exports at 30 fps (or the native Remotion fps) and do not change the frame rate per platform.

### Gaps
- No official pixel safe zones exist for organic Reels, Shorts or TikTok, so all pixel numbers above are estimates.
- I did not find official 2026 maximum file sizes or maximum lengths for TikTok in-app uploads.
- Telegram video specs were not researched.
- I found no official statement on whether Instagram accepts 60 fps for Reels or keeps it.

## New features 2025–2026 (with launch dates)

### Takeaway
2025–2026 brought longer formats (3-minute Reels and Shorts), testing tools (Instagram Trial Reels, YouTube Test & Compare and Shorts video-cut tests), free AI dubbing on both Meta and YouTube, generative video inside Shorts (Veo 2, then Veo 3 Fast), Meta's standalone Edits app, and stricter originality enforcement on Instagram (account-level, no recommendations for aggregators).

### Cited Findings
**Instagram / Meta**
- **Trial Reels:** launched **10 Dec 2024**. Trial Reels are shown only to non-followers. The creator can share one with followers later, or set it to auto-share if it performs well. After tests of almost a year it was opened to all professional accounts (one guide dates the expansion to July 2025). Eligibility figures conflict (200 vs 1,000 followers). Single-source guides report a limit of 20 per day and in-app scheduling from April 2026. — [Meta Newsroom 2024-12](https://about.fb.com/news/2024/12/trial-reels-try-content-non-followers/); [TechCrunch 2024-12-10](https://techcrunch.com/2024/12/10/instagram-rolls-out-trial-reels-that-arent-shown-to-a-creators-followers); [Instagram Creators blog](https://creators.instagram.com/blog/instagram-trial-reels); [Sprout Social](https://sproutsocial.com/insights/instagram-trial-reels/); [superprofile guide](https://superprofile.bio/guides/instagram-trial-reels.md)
- **Edits app (Meta):** launched **22 Apr 2025** (Buffer gave 30 Apr as the arrival date). At launch it offered 10-minute camera capture, a frame-accurate timeline, green screen, transitions, auto-enhance, export without watermark, direct sharing to IG and FB, and real-time insights such as skip rate. The **17 Dec 2025 update** added SAM 3-powered effects on people or objects (Scribble, Outline, Glitter), object blurring, Reels remix inside Edits with credit, **title cards**, **storyboards** with teleprompter, a library of text styles, more fonts (including Indic), and **shareable templates** built on trending music and beat-matched cuts. Keyframes were listed as "coming". — [Meta Newsroom: Introducing Edits (with Dec 17, 2025 update)](https://about.fb.com/news/2025/04/introducing-edits-streamlined-video-creation-app/); [Buffer](https://www.buffer.com/resources/instagram-edits); [Android Authority (no templates at launch)](https://www.androidauthority.com/instagram-edits-app-reels-3559355)
- **3-minute Reels and the 3:4 grid:** January 2025 (see Specs).
- **Meta AI translations (dubbing with optional lip sync):** rolled out globally on **19 Aug 2025**, English↔Spanish first. Hindi and Portuguese were added **9 Oct 2025**, with Arabic, Indonesian, French, Thai and Vietnamese announced for Facebook and French, German, Italian, Japanese and Korean for Instagram. Later Indic languages followed (Bengali, Tamil, Telugu, Marathi, Kannada). It is free for all public Instagram accounts in countries where Meta AI is available (Facebook needs 1,000+ followers). Translated Reels are labelled, and viewers can switch translation or lip sync off. — [TechCrunch 2025-08-19](https://techcrunch.com/2025/08/19/meta-rolls-out-ai-powered-translations-to-creators-globally-starting-with-english-and-spanish/); [TechCrunch 2025-10-09](https://techcrunch.com/2025/10/09/meta-adds-hindi-and-portuguese-support-for-its-ai-translation-feature-for-reels); [Meta Newsroom 2025-10](https://about.fb.com/news/2025/10/discover-reels-around-world-meta-ai-translation/); [Instagram Creators blog](https://creators.instagram.com/blog/meta-ai-translations)
- **Originality enforcement:**
  - The policy started in 2022: Reels reposted from elsewhere are less likely to be recommended, and third-party watermarks (for example TikTok) are detected and demoted. — [Engadget](https://www.engadget.com/instagrams-algorithm-overhaul-will-reward-original-content-and-penalize-aggregators-130018977.html); [TechCrunch 2022-04-20](https://techcrunch.com/2022/04/20/instagram-ranking-system-recommend-original-content/)
  - Ranking was updated in April 2024 to favour small original creators. — [TechCrunch 2024-04-30](https://techcrunch.com/2024/04/30/instagram-is-updating-its-ranking-systems-to-surface-more-content-from-smaller-original-creators)
  - **30 Apr 2026:** the policy was extended to photos and carousels and applied **account-wide**. Accounts that repost too much become ineligible for recommendations; followers still see their posts. Changing playback speed or adding the original poster's name does not count as transformation. Added commentary, humour, unique text, creative edits or voiceover does count. — [Tubefilter 2026-04-30](https://tubefilter.com/2026/04/30/instagram-removes-algorithm-recommendations-repost-content-aggregator); [PetaPixel 2026-04-30](https://petapixel.com/2026/04/30/new-instagram-policies-target-reposted-content/); [MediaPost](https://www.mediapost.com/publications/article/414773/instagram-algorithm-update-deprioritizes-unorigina.html)
- **Hashtag cap:** a limit of **5 hashtags per post or Reel** was announced **19 Dec 2025** and is rolling out gradually (previously 30). — [Social Media Today](https://www.socialmediatoday.com/news/instagram-implements-new-limits-on-hashtag-use/808309/); [Business Today 2025-12-19](https://www.businesstoday.in/technology/news/story/no-more-hashtag-stuffing-instagram-limits-hashtag-usage-to-just-5-per-reel-and-post-507444-2025-12-19)
- **Google and Bing indexing:** from **10 Jul 2025**, public posts from professional accounts whose owners are 18+ (including Reels, captions and hashtags) can appear in Google and Bing results. This is on by default, with an opt-out setting. Stories are not indexed. — [Birdeye](https://birdeye.com/blog/instagram-search-indexing-update/); [Inman 2025-07-11](https://www.inman.com/2025/07/11/with-instagrams-latest-update-posts-can-now-boost-your-seo/); [Yext](https://www.yext.com/blog/instagram-expands-reach-google)
- **Interactive stickers and caption polls on Reels:** Instagram's business blog says the poll, quiz and emoji-slider stickers from Stories are available on Reels (undated, and rollout varies by account). Caption polls with 2–4 options (max 25 characters each) exist on Reels and feed posts, documented as a caption add-on in Meta's developer docs. — [Instagram Business blog](https://business.instagram.com/blog/new-features-instagram-reels-easier-than-ever); [Meta developer docs: caption add-ons](https://developers.facebook.com/documentation/instagram-platform/content-publishing/caption-add-ons)
- **Caption links:** an April 2026 report describes clickable caption links capped at 10 per month, possibly tied to Meta Verified (single source). Metricool reports that linking Reels in a series ends **28 Oct 2026**. — [Social Media Examiner](https://www.socialmediaexaminer.com/new-instagram-tools-to-drive-traffic-optimize-your-content-and-establish-branding/); [Metricool Instagram news 2026](https://metricool.com/instagram-news/)

**YouTube**
- **Shorts up to 3 minutes:** 15 Oct 2024 (see Specs). The same announcement added Shorts templates and a trends page. — [YouTube Blog](https://blog.youtube/news-and-events/tall-updates-coming-to-shorts/)
- **Veo in Shorts:** Veo 2 came to Dream Screen on **13 Feb 2025**. At **Made on YouTube, 16 Sep 2025**, a custom **Veo 3 Fast** was announced as free in Shorts. It produces 8-second clips with sound from text (480p per TechCrunch and Business Standard; one source says 720p). The same event announced "Edit with AI" and remix tools. Every Veo clip carries a SynthID watermark and an AI label. — [YouTube Blog: Made on YouTube 2025](https://blog.youtube/news-and-events/generative-ai-creation-tools-made-on-youtube-2025/); [TechCrunch 2025-09-16](https://techcrunch.com/2025/09/16/youtube-announces-new-generative-ai-tools-for-shorts-creators); [TechCrunch 2025-02-13](https://www.techcrunch.com/2025/02/13/youtube-shorts-adds-veo-2-so-creators-can-make-gen-ai-videos); [TechRadar](https://www.techradar.com/ai-platforms-assistants/youtube-shorts-now-lets-you-turn-text-into-8-second-videos-using-veo-3s-ai-magic)
- **Auto-dubbing:** this is now available to all creators in **27 languages**, with coverage of the full expansion dated around 5 Feb 2026. "Expressive Speech" keeps the creator's tone and covers 8 languages (EN, FR, DE, HI, ID, IT, PT, ES). **Lip sync** is still experimental for select channels; an Oct 2025 report said it was limited to 1080p (no 4K). Uzbek is not confirmed among the supported languages. — [YouTube Help: Use automatic dubbing](https://support.google.com/youtube/answer/15569972); [YouTube Blog: expressive speech](https://blog.youtube/news-and-events/youtube-auto-dubbing-expressive-speech/); [India TV 2026-02-05](https://www.indiatvnews.com/technology/news/youtube-auto-dubbing-feature-expands-to-all-users-now-supports-27-languages-2026-02-05-1029070); [Android Authority, Oct 2025](https://www.androidauthority.com/youtube-auto-dubbing-lip-sync-videos-3606928/)
- **Test & Compare:**
  - Thumbnail A/B testing came in 2024. **Title testing** (up to 3 titles, thumbnails or combinations) was shown at Made on YouTube Sep 2025 and reached creators **9 Dec 2025**. It is desktop-only for creators with advanced features.
  - The **official help says A/B testing is not available for Shorts**.
  - A **video-cut test** (2–3 versions of the video itself, judged by retention, with 7 days to pick) is reported to start with Shorts in Sep 2026 (single source).
  — [YouTube Help: A/B test titles & thumbnails](https://support.google.com/youtube/answer/16391400); [Tubefilter 2025-07-16](https://www.tubefilter.com/2025/07/16/youtube-feature-test-and-compare-titles-thumbnails/); [PPC Land](https://ppc.land/youtube-to-test-up-to-3-versions-of-one-video-on-real-viewers-shorts-too/); [PPC Land: video tests](https://ppc.land/youtubes-video-tests-will-give-creators-seven-days-to-pick-a-winning-cut/)
- **Shorts related-video link:** one clickable link under the handle to another video on the same channel. It is set in Studio on desktop and needs a verified channel. — [YouTube Help](https://support.google.com/youtube/answer/14075157); [vidIQ](https://vidiq.com/blog/post/youtube-related-links-connect-shorts-long-videos)
- **Made on YouTube 2026 (23 Sep 2026):**
  - **Shorts series** (seasons and episodes, with sequential playback), rolling out from 23 Sep.
  - Text Posts recommended in the Shorts feed.
  - GIF comments, including on Shorts ("this fall").
  - Separately, a full-screen mode for Shorts was reported on 25 Jun 2026.
  — [9to5Google 2026-09-23](https://9to5google.com/2026/09/23/made-on-youtube-2026/); [Digital Trends](https://www.digitaltrends.com/home-theater/youtube-is-giving-shorts-a-tv-sized-makeover-complete-with-seasons-episodes-and-sequential-playback/); [GSMArena](https://m.gsmarena.com/newscomm-73458.php)

**TikTok**
- **Symphony** (ads and creative AI suite): Creative Studio offers digital avatars that read a script, translation and dubbing to localise videos, and voiceover avatars in 30+ languages. Image-to-Video and Showcase Products produce 5-second clips. These were updated **16 Jun 2025** (including AI Dubbing via WPP Open). AI-generated video ads can now run up to 30 seconds (previously 15). Creative Studio output is auto-labelled "AI-generated". — [TikTok Newsroom 2025-06-16](https://newsroom.tiktok.com/tiktok-symphony-updates?lang=en); [TikTok for Business: Symphony](https://ads.tiktok.com/business/en/blog/tiktok-symphony-ai-creative-suite); [TikTok for Business: Creative Studio](https://ads.tiktok.com/business/en-US/blog/symphony-creative-studio); [MediaPost](https://www.mediapost.com/publications/article/419351/tiktok-updates-its-gen-ai-video-ad-creation-capabi.html)
- **AI transparency updates, Nov 2025:** a test of an AIGC slider in "Manage Topics" to control how much AI content appears in For You, and invisible watermarks on content made with TikTok tools or uploaded with C2PA Content Credentials. — [TikTok Newsroom 2025-11-19](https://newsroom.tiktok.com/more-ways-to-spot-shape-and-understand-ai-content?lang=en)

### Inferences
- For a Remotion pipeline, the features that matter most are covers that survive the 3:4 crop, the safe box, original (non-watermarked) files per platform, and the optional use of free platform dubbing (Meta: EN/ES/HI/PT and more; YouTube: 27 languages) to reach Russian or English speakers. Uzbek source audio is likely unsupported for automatic dubbing today, so verify this in each app.
- Trial Reels are the practical way to A/B test hooks and covers on Instagram. On YouTube, Shorts A/B testing is not officially available, apart from the 2026 video-cut test from a single source.
- Shorts series (Sep 2026) suits episodic clinic topics, for example a "Myths" series.

### Gaps
- No official 2025–2026 source found for: Reels "Add Yours" on Reels, Reels chapters, YouTube Shorts chapters, or pinned-comment changes.
- I did not verify TikTok auto-captions, on-screen text indexing or TikTok search keyword features from official sources.
- I did not confirm whether Meta AI translations or YouTube auto-dubbing accept **Uzbek or Russian** as a source or target language.
- The launch dates of Reels stickers and caption polls are not established.

## Publishing practices: frequency, timing, hashtags vs keywords, cross-posting, A/B testing

### Takeaway
Mosseri gives no fixed cadence, and the strongest ranking signals are watch time, likes per reach and sends per reach. Hashtags are capped at 5 on Instagram, so keyword-rich captions matter more now that Instagram posts are indexed by Google (July 2025). Cross-posting is fine if each platform gets a clean, unwatermarked original. Watermarked reposts and aggregation are demoted on Instagram.

### Cited Findings
- Mosseri's main Instagram ranking signals are **watch time, likes per reach and sends per reach**. Sends weigh a little more for reaching non-followers, likes a little more for reaching followers. — [Buffer: Instagram algorithm 2026](https://buffer.com/resources//instagram-algorithms/); [Social Media Today](https://www.socialmediatoday.com/news/instagram-chief-shares-algorithm-insights-and-posting-tips/831326/); [onlinemarketing.de](https://onlinemarketing.de/social-media-marketing/instagram-algorithmus-2025)
- Frequency: Mosseri says cadence varies ("for some people posting five times a day works great, for others once a month"). Third-party heuristics recommend 3–5 Reels per week, or 2–3 feed and Reels posts per week (Dash Social analysis). — [t3n](https://t3n.de/news/instagram-chef-mosseri-warum-viele-reels-views-kein-zeichen-fuer-erfolg-sind-1744320/); [SocialPilot](https://www.socialpilot.co/es/blog/instagram-reels-algorithm)
- Hashtags: there is a cap of 5 per post (Dec 2025). Mosseri says "some specific tags actually perform better". — [Social Media Today](https://www.socialmediatoday.com/news/instagram-implements-new-limits-on-hashtag-use/808309/); [LatestLY](https://www.latestly.com/technology/instagram-caps-hashtags-at-five-per-post-in-new-policy-shift-amidst-head-of-instagram-mosseris-myth-claims-7245760.html)
- SEO: public professional-account posts, captions and hashtags have been indexable by Google and Bing since 10 Jul 2025. — [Birdeye](https://birdeye.com/blog/instagram-search-indexing-update/); [Kapwing](https://www.kapwing.com/resources/instagram-posts-in-google-search-what-creators-need-to-know/)
- Cross-posting and watermarks: Instagram detects third-party watermarks and demotes those videos. Since April 2026, repost-heavy accounts lose recommendations account-wide. — [Engadget](https://www.engadget.com/instagrams-algorithm-overhaul-will-reward-original-content-and-penalize-aggregators-130018977.html); [Tubefilter 2026-04-30](https://tubefilter.com/2026/04/30/instagram-removes-algorithm-recommendations-repost-content-aggregator)
- A/B testing:
  - Instagram Trial Reels, shown to non-followers first. — [Meta Newsroom](https://about.fb.com/news/2024/12/trial-reels-try-content-non-followers/)
  - YouTube Test & Compare covers titles and thumbnails on long-form only, not Shorts. — [YouTube Help](https://support.google.com/youtube/answer/16391400)
  - The YouTube Shorts video-cut test (2026) is reported by one source only. — [PPC Land](https://ppc.land/youtubes-video-tests-will-give-creators-seven-days-to-pick-a-winning-cut/)

### Inferences
- The pipeline should export a separate clean file per platform with no burned-in logos from other apps, and write a keyword-rich caption: a first line with the condition name in Uzbek and Russian, plus ≤5 hashtags.
- Content made in-house in Remotion counts as "original" by Meta's definition (unique text, creative edits, voiceover), so the clinic's own animated videos face no originality risk. Reusing other people's clips would.
- Design for "sends", meaning shareable advice cards, since sends drive reach to non-followers.

### Gaps
- I found no reliable primary source for "best time to post" in 2025–2026. Only vendor studies exist, and none are specific to Uzbekistan.
- I found no official 2025–2026 TikTok or YouTube Shorts guidance on posting frequency.
- I found no official statement on whether YouTube or TikTok demote videos carrying Instagram or TikTok watermarks in 2025–2026.

## Accessibility: burned-in captions vs platform captions, alt text

### Takeaway
I did not research this sufficiently. Neither the platforms nor the trade press gave 2025–2026-specific sourced guidance in my searches. Relevant tangents: Meta's Edits app added a library of caption text styles and more fonts (Dec 2025), and YouTube lists AI help with scripts, thumbnails and infographics as not needing disclosure.

### Cited Findings
- Edits (Dec 17, 2025 update) added a library of text and caption styles and more fonts, including for Indic languages. — [Meta Newsroom](https://about.fb.com/news/2025/04/introducing-edits-streamlined-video-creation-app/)
- Since July 2025, captions and hashtags of public professional Instagram posts are indexed by search engines. Spoken words are not included in what sources list as indexed. — [Birdeye](https://birdeye.com/blog/instagram-search-indexing-update/)

### Inferences
- Burned-in captions remain necessary for Uzbek content, because platform auto-captions are unlikely to support Uzbek (unverified). They must sit inside the safe box (y 270–1250 on 1080x1920) so the UI does not cover them.
- Put the key spoken claims into the text caption, which is indexed, because the voice track is not indexed.

### Gaps
- I did not verify which languages Instagram, YouTube or TikTok auto-captions support (Uzbek or Russian) in 2026.
- I did not verify Instagram alt-text support for Reels, or YouTube or TikTok accessibility updates in 2025–2026.
- I found no official data on burned-in vs platform captions and performance.

## AI-generated content labelling (C2PA, "AI info"), relevant to AI voices and animations

### Takeaway
All three platforms require labels mainly for **realistic** AI content. Clearly animated or stylised content and the creator's own cloned voice for voiceover are exempt on YouTube, and stylised content is exempt on Instagram. A realistic synthetic voice of a real person (for example a doctor saying something they did not say) needs disclosure. Instagram (Dec 2026) and TikTok both read C2PA and other AI signals, and Instagram now removes **undisclosed** realistic AI content from recommendations.

### Cited Findings
- **YouTube** (Help: "Disclosing use of altered or synthetic content"):
  - Disclosure is required when content makes a real person appear to say or do something they didn't, or when AI music is the main focus.
  - Exempt: "Cloning one's own voice to create voice overs or dubs", beauty filters, AI help with script, outline, thumbnail, title or infographic, and "an AI-generated or altered animation of a missile in a fully animated video".
  - Labels for non-photorealistic or animated content and non-music AI audio may appear in the expanded description. Photorealistic content gets a label on the player.
  - YouTube may add labels itself, and a label alone does not affect recommendations or monetisation.
  — [YouTube Help 14328491](https://support.google.com/youtube/answer/14328491?hl=en); [YouTube Blog: improving AI labels (2026)](https://blog.youtube/news-and-events/improving-ai-labels-viewers-creators/?pubDate=20260527); [YouTube Help: "How this content was made"](https://support.google.com/youtube/answer/15447836?hl=en)
- Veo-generated Shorts automatically get a "generated with AI" label and a SynthID watermark. — [TechRadar](https://www.techradar.com/ai-platforms-assistants/youtube-shorts-now-lets-you-turn-text-into-8-second-videos-using-veo-3s-ai-magic); [Yahoo/Engadget (Oct 2024)](https://www.engadget.com/entertainment/youtube/youtube-shorts-can-now-run-up-to-three-minutes-160002081.html?src=rss)
- **Meta / Instagram:**
  - The "Made with AI" label was renamed "AI info" in 2024. Detection uses C2PA and IPTC indicators. An AI label may be required for photorealistic video or **realistic-sounding audio** that was digitally created or altered. — [Meta Help: AI content labeling](https://www.meta.com/help/artificial-intelligence/1783222608822690/); [Meta Newsroom 2024-04](https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content/)
  - **2 Dec 2026:** undisclosed realistic AI content becomes **ineligible for recommendations to new audiences**, and repeat-offender profiles lose recommendation eligibility. Creators are warned before publishing if a file carries "industry-standard AI signals". "Clearly stylized content [cartoons, digital art] doesn't require disclosures", and neither do minor AI edits. A new "Captured with a camera" label was added. — [TechCrunch 2026-12-02](https://techcrunch.com/2026/12/02/instagram-cracks-down-on-undisclosed-realistic-ai-generated-content/); [PetaPixel 2026-12-03](https://petapixel.com/2026/12/03/ai-generated-photos-that-look-real-now-require-a-label-on-instagram/)
  - Meta AI-translated Reels are labelled as translated. — [Meta Newsroom 2025-10](https://about.fb.com/news/2025/10/discover-reels-around-world-meta-ai-translation/)
- **TikTok:**
  - TikTok auto-labels AIGC from other platforms via C2PA Content Credentials.
  - Since **Nov 2025** it adds invisible watermarks to content made with TikTok tools or uploaded with C2PA, and is testing an AIGC feed control.
  - More than 1.3 billion videos were labelled by Mar 2026, and more than 3 billion by Sep 2026. TikTok is joining the C2PA Steering Committee (Sep 2026).
  - Symphony Creative Studio output is auto-labelled "AI-generated".
  — [TikTok Transparency](https://www.tiktok.com/transparency/en/supporting-responsible-transparent-ai-generated-content/); [TikTok Newsroom 2025-11-19](https://newsroom.tiktok.com/more-ways-to-spot-shape-and-understand-ai-content?lang=en); [TikTok Newsroom 2026-03-10](https://newsroom.tiktok.com/tiktok-ssa-shares-more-ways-to-spot-shape-and-understand-ai-generated-content?lang=en-ZA); [TikTok Newsroom 2026-09-15](https://newsroom.tiktok.com/helping-people-spot-and-understand-ai-generated-content-on-tiktok-ca?lang=en-CA); [TikTok Symphony](https://ads.tiktok.com/business/en/blog/tiktok-symphony-ai-creative-suite)

### Inferences
- Keynote-style animated explainers rendered in Remotion count as "clearly stylised" or animated on all three platforms, so no label is needed for the visuals.
- **The AI voices are the grey zone.** A local TTS voice or ElevenLabs voice that sounds realistic and stands for no real person is not explicitly covered. YouTube places non-music AI audio disclosure in the description, and Meta asks for labels on "realistic-sounding audio".
  - Voices cloned from **other real people** (for example from YouTube clips of other creators) and presented as if those people speak would need disclosure on YouTube ("real person appear to say…"), and probably on Meta too.
  - Safest practice: tick the AI disclosure when the voice is a clone of a real, identifiable person, and keep a plain "AI ovoz" note in the caption.
- Check whether ElevenLabs or other tools write C2PA metadata into audio or MP4. If they do, Instagram may auto-label or warn, and TikTok will auto-label. Remotion output carries no C2PA metadata by default (inference, not verified).

### Gaps
- No platform states explicitly whether a realistic **non-cloned synthetic narrator voice** (TTS) over an animation needs disclosure.
- I did not confirm whether ElevenLabs output embeds C2PA, or whether Meta and TikTok detect audio-only AI signals.
- No guidance specific to medical or health AI content on labelling was found in this research.
