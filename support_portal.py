"""
==============================================================================
COSMIC BYTE SUPPORT PORTAL  —  app version: 2.41.1
==============================================================================

What this file is:
  - Streamlit chat UI for customer support (deployed at the company's URL)
  - Claude Haiku 4.5 backend with web search enabled for third-party brands
  - Per-product knowledge base loaded into the system prompt based on product
    detection (page title -> product name -> manual)
  - Logging, feedback capture, admin dashboard

Key dicts (search for these to navigate):
  - PRODUCT_URLS           -> buy links per product
  - PRODUCT_MANUALS        -> full per-product manual blob (the big one)
  - THIRD_PARTY_BRANDS     -> keyword -> brand-name (powers web-search trigger)
  - THIRD_PARTY_BRAND_URLS -> brand -> brand-site URL
  - THIRD_PARTY_BRAND_MANUALS -> brand -> manual blob. Wired into the
                                  system prompt at the API call site: when
                                  detect_third_party_brand matches and a
                                  manual exists, it's injected directly
                                  (web search is skipped). For brands with
                                  no manual on file, web search is used as
                                  fallback. Keys are bare brand names
                                  matching detect_third_party_brand output
                                  (Gateron, Kailh, Outemu, Moza, Cammus).

------------------------------------------------------------------------------
DEPLOYMENT (current as of v2.24.1, 2026-05-09)
------------------------------------------------------------------------------
This file runs on Render. The Discord bot (discord_bot.py) runs on a
SEPARATE Hetzner VPS as of 2026-05-09 and writes its OWN log file there;
the portal fetches new Discord conversations from the bot's HTTP API.

Where it runs:
  Host          : Render web service
  Primary URL   : https://ai.thecosmicbyte.com
  Process       : Streamlit on Render's $PORT, launched by run.py.
                  run.py also patches Streamlit's X-Frame-Options for
                  embedding and injects OG meta tags. As of 2026-05-09
                  it no longer launches the Discord bot subprocess --
                  the bot is on the VPS.
  Persistent disk: /var/data on Render (CB_DATA_DIR env var, defaults
                  here). Holds support_log.jsonl + chat_history.json
                  + digest_state.json. Survives restarts/redeploys.

Required env vars on Render:
  ADMIN_PASSWORD       -- admin dashboard login
  ANTHROPIC_API_KEY    -- AI responses on the web side
  GMAIL_APP_PASSWORD   -- daily digest email auth
  GMAIL_SENDER         -- daily digest email from-address
  CB_DATA_DIR          -- /var/data (persistent disk mount path)
  BOT_API_URL          -- e.g. http://5.223.52.60:8080
                          (the VPS bot's log API URL).
                          If unset, portal falls back to local-only
                          and silently misses new Discord rows.
  BOT_API_SECRET       -- shared secret matching VPS env var
                          LOG_API_SECRET. Sent as Bearer header.

Optional env vars (have sane defaults):
  BOT_API_TIMEOUT_S    -- 10 (HTTP timeout for bot API fetch)
  BOT_API_CACHE_TTL_S  -- 30 (how long portal caches a fetch result)
  BOT_API_FETCH_LIMIT  -- 1000 (max rows per fetch)

Vars that USED to be required but no longer are (delete from Render
if still present):
  DISCORD_BOT_TOKEN          -- bot moved to VPS
  DISCORD_GUILD_ID           -- bot moved to VPS
  DISCORD_SUPPORT_CHANNEL_ID -- bot moved to VPS
  DISCORD_BOT_REPLY_TO_DMS   -- bot moved to VPS
  QUOTAGUARDSTATIC_URL       -- proxy not needed; QuotaGuard cancelled

How Ronak deploys changes to this file:
  1. Push to GitHub main branch.
  2. Render auto-deploys (~3-5 minutes).
  3. Watch Render dashboard's Logs tab for build status. Look for
     "Build successful" -> "Your service is live". The startup
     banner ("[support_portal_v2] starting up - app version X.Y.Z",
     "bot API merge enabled -> ..." etc.) appears the first time
     someone visits the page after deploy, NOT during the deploy
     itself, because of stdout buffering across os.execvp.

There is no manual deploy. Everything goes through GitHub -> Render.

How Ronak deploys env-var changes:
  1. Render dashboard -> service -> Environment.
  2. Add/edit/delete the variable.
  3. Save Changes -- Render auto-redeploys with the new env.

Companion service:
  discord_bot.py runs on a Hetzner VPS at 5.223.52.60 (NOT here).
  See discord_bot.py's DEPLOYMENT section for the bot side. As of
  v2.24.0 the portal fetches new Discord conversation rows from the
  bot's GET /log/recent endpoint (Bearer-auth, BOT_API_SECRET) and
  merges them with the local log for admin dashboard / digest views.

------------------------------------------------------------------------------
ASSISTANT EDIT PROTOCOL  (READ THIS BEFORE EDITING THE FILE)
------------------------------------------------------------------------------
The user does NOT edit this file manually -- only the assistant edits it.
Therefore every edit you make is the only record of what changed. If you skip
the changelog, the change is lost from history.

PRE-EDIT CHECKLIST (run through these before saving):
  [ ] 1. Confirm you can ast.parse the file as-is (input is valid Python).
  [ ] 2. Read the latest 1-2 changelog entries to see what was just done.
  [ ] 3. Decide your version bump:
            X (major)  - rewrite, breaking change, restructure
            Y (minor)  - new section, new product, new feature
            Z (patch)  - bug fix, wording tweak, small addition
  [ ] 4. Make your code edits.

POST-EDIT CHECKLIST (run through these before delivering the file):
  [ ] 1. Bump __version__ on the line below this docstring to the new vX.Y.Z.
  [ ] 2. Update "app version: X.Y.Z" on the title line of this docstring.
  [ ] 3. Add a new entry at the TOP of the changelog with today's actual date
         (not a placeholder), the new version, "-- Claude", and 1-N bullets
         describing what changed and why.
  [ ] 4. Run ast.parse again. If it fails, fix and re-run. Do not deliver a
         file that doesn't parse.
  [ ] 5. When delivering the file to the user, mention the new version
         number explicitly so they know it's been logged.

NOTES ON THE FORMAT:
  - The docstring uses triple-double-quotes. Do NOT type a literal sequence
    of three double-quote characters anywhere inside this docstring -- it
    will close the docstring early and break the file. If you need to refer
    to triple-quoted strings, use the words "triple-quote" or "the closing
    quotes" in prose.
  - If the user appears to have made manual edits between sessions despite
    saying they don't, add a "(undated, between sessions)" entry above
    yours to capture whatever you can infer from a diff.

CHANGELOG FORMAT:
  vX.Y.Z (YYYY-MM-DD) -- author
       - bullet describing change

------------------------------------------------------------------------------
CHANGELOG (newest entry first)
------------------------------------------------------------------------------

v2.41.1 (2026-12-03) -- Claude
  - Upload button: the generic
    primary rule (same specificity,
    declared later) was winning over
    the uploader's secondary-outline
    rule on Render's Streamlit.
    Uploader selector made more
    specific; Upload now renders as
    the orange-outline secondary.
v2.41.0 (2026-12-03) -- Claude
  - BRAND ALIGNMENT to Cosmic Byte
    Brand Guidelines v1.0 (July
    2026), matching the warranty
    portal token-for-token:
    * :root tokens -> #0a0f15 canvas,
      #101820 / #17212c surfaces,
      rgba(184,190,196,.14) lines,
      #F4F6F8 / #B8BEC4 / #8b939b
      text; hover accent = white.
    * Logo: the supplied 3D brand
      mark (transparent PNG, 12 KB)
      replaces the 245 KB flat
      mark; no background box.
    * Top strip "COSMIC BYTE · AI
      SUPPORT" (same bar as the
      warranty portal).
    * Headings Bricolage 800;
      labels/eyebrows 11px.
    * Buttons on the real Streamlit
      hooks (the old .stButton rules
      no longer matched): primary =
      orange/dark UPPERCASE pill
      with white hover; quick
      questions + "show earlier" =
      ghost outline; Upload =
      secondary orange outline.
    * Customer bubbles no longer
      solid orange (5% rule): dark
      surface with orange edge.
    * Footer redesigned as a card:
      help line + WARRANTY CLAIM
      (-> warranty.thecosmicbyte.com,
      replaces Raise a ticket) /
      Email / Phone, then the locked
      "BUILT WITH ♥ IN PUNE, INDIA"
      string, site + policy links
      and version.
    * Greeting: "Hi!" -> "Hi." (no
      exclamation marks in UI).
    Orange background glows kept
    (operator decision).
v2.40.1 (2026-12-03) -- Claude
  - UI: removed the ~150px blank
    band above the header. Cause:
    the padding-top:0 rules targeted
    `.main .block-container`, but
    current Streamlit renders the
    container as stMainBlockContainer
    so the 96px default padding
    stayed; plus four zero-height
    style-injection blocks each took
    a 16px flex gap. New CSS targets
    stMainBlockContainer (0.75rem),
    hides pure-<style> markdown
    blocks (their CSS still applies)
    and takes the glow holder out of
    flow. Verified live: header y
    160px -> 12px, glow intact.
v2.40.0 (2026-12-03) -- Claude
  - MEMORY FIX (Render OOM restarts
    on 24 Nov, 1 Dec, 3 Dec: "used
    over 2GB"). Root cause: the
    conversation log (42 MB / 15k
    rows on disk) was re-read and
    re-parsed in full on EVERY
    Streamlit rerun (auto_daily_
    digest() ran its refresh +
    merge BEFORE checking whether a
    digest was due), on every
    customer message (log_
    conversation), and twice per
    admin rerun (render_admin),
    with extra full copies parked
    in st.session_state.log (never
    read). Each parse allocates a
    few hundred MB; overlapping
    parses crossed the 2 GB limit.
    Changes:
    * _sync_log_from_disk_unlocked()
      replaces every full re-parse:
      remembers the byte offset of
      the last line consumed and
      tail-reads only NEW complete
      lines (falls back to a full
      reload if the file shrank or
      the offset no longer sits on
      a line boundary).
    * auto_daily_digest() returns
      immediately unless the date
      has actually rolled over.
    * get_merged_log() memoises the
      merged+sorted view in the
      shared store (keyed on log
      version, row count, remote
      fetch time) and builds it
      from SHALLOW COPIES, so the
      IST conversion no longer
      mutates cached UTC rows (that
      would otherwise have been
      written back to disk by
      update_feedback's rewrite).
    * render_admin() no longer
      re-parses the file or copies
      the log into session state;
      it reads the memoised merged
      view directly.
    * st.session_state.log
      assignments removed (3x) --
      nothing ever read it.
    * _rewrite_log_to_disk() records
      the new file size as the sync
      offset so the next sync does
      not misread.
    * shared store gains
      log_disk_offset, log_version,
      merged_cache.
    Expected: flat ~250-400 MB
    instead of a 0.7-2 GB sawtooth.
    No behaviour change for
    customers or the admin view.
v2.39.0 (2026-07-07) -- Claude
  - WebSocket bandwidth: render only
    the most recent 12 chat messages
    per rerun; older messages load on
    demand via a "show earlier" button.
    Streamlit re-sends all rendered
    elements over the WebSocket on
    every rerun, so capping the render
    window cuts WebSocket egress on
    long/persisted chats (feedback and
    quick-question reruns get cheaper
    too). Static-asset HTTP egress was
    already handled at the Cloudflare
    edge; this addresses the remaining
    WebSocket share.

v2.38.0 (2026-05-20) -- Claude
  - Admin login delivery reworked.
    Removed the manual Email/WhatsApp/
    SMS picker. Now: the admin enters
    their email and "Send code" fans
    the SAME code out to EMAIL +
    WHATSAPP at once. The code screen
    has a "Resend via SMS" button that
    fails over to EMAIL + SMS (a fresh
    code; latest wins). Email is the
    guaranteed channel; WhatsApp/SMS
    are best-effort and skipped (not
    hard-failed) if no admin phone is
    configured.
  - Email->phone pairing: ADMIN_CONTACTS
    ("email:phone, email2:phone2"); if
    unset, falls back to the first
    ADMIN_PHONES entry (single-admin).
  - The code screen lists which
    channels actually delivered and
    shows any per-channel failure
    reason inline.
  - Rate limit counts one slot per
    request (not per channel), so a
    send still = 1 of 3 per 15 min.
  NOTE on the "30 seconds": I wired
  Resend to trigger the Email+SMS
  failover on demand (no hard 30s
  cooldown — the 3/15min limit already
  guards spam). If you want an enforced
  30s wait or an AUTOMATIC failover
  after 30s with no click, say so.

v2.37.2 (2026-05-20) -- Claude
  - Admin mobile field: removed the
    "+91 98765 43210" sample (it read
    like a pre-filled value) and now
    pre-fills "+91 " by default so the
    operator just types the 10 digits.
  - Diagnostics: the WhatsApp/SMS/
    email senders now return a REASON,
    and a failed send shows it on the
    login screen (e.g. "LimeChat
    returned HTTP 401 …", "SMS_TPL_URL
    is not set", "gateway body lacked
    success marker"). No more digging
    through Render logs to find why a
    code didn't go out. (Reasons are
    also still logged.)

v2.37.1 (2026-05-20) -- Claude
  - BUGFIX: a bare "?admin" URL (no
    =value) parses as an EMPTY string
    in Streamlit, which is falsy, so
    the v2.37.0 trigger (bool(value))
    never opened the panel. Now keys
    on the "admin" param being PRESENT
    (when no ADMIN_URL_KEY is set), so
    /?admin works. (/?admin=1 already
    worked; only the bare form was
    broken.) With ADMIN_URL_KEY set,
    the value must still match.

v2.37.0 (2026-05-20) -- Claude
  - Admin login now supports SMS and
    WhatsApp codes in addition to
    email. Ported from the Cosmic
    Byte WooCommerce OTP plugin so
    the SAME credentials are reused:
      * WhatsApp -> LimeChat CVF-events
        API (fires the approved
        "cosmicbyte_otp" template).
        Env: LIMECHAT_AUTH_VALUE
        (required), LIMECHAT_URL,
        LIMECHAT_AUTH_HEADER_NAME,
        LIMECHAT_FB_ACCOUNT_ID,
        LIMECHAT_EVENT_NAME.
      * SMS -> URL-template bulk
        gateway (##phone## ##otp##
        ##message## placeholders).
        Env: SMS_TPL_URL (required),
        SMS_TPL_METHOD, _SUCCESS_MATCH,
        _STRIP_PLUS.
      * ADMIN_PHONES -- whitelist of
        admin mobile numbers.
    Login screen gained an Email /
    WhatsApp / SMS selector. The
    email path (Brevo/Gmail) is
    UNCHANGED and remains the default.
    OTP rate-limit, hashing, expiry,
    and verify all reuse the existing
    machinery keyed by identifier.
  - Admin entry hidden: the visible
    "Admin" button is removed. The
    panel now opens only via the URL
    ?admin (e.g. /?admin), or
    ?admin=KEY if ADMIN_URL_KEY is
    set. OTP still gates real access.
  NOTE: cannot test live here — needs
  the LimeChat/SMS env values set in
  Render and a visual check on deploy.

v2.36.0 (2026-05-20) -- Claude
  - BUGFIX (admin OTP login): a
    FAILED email send was still
    counted against the per-email
    rate limit (3 / 15 min). So if
    delivery was broken, the admin
    got locked out ("Too many code
    requests") without ever
    receiving a code. Now the send
    is attempted FIRST and the code
    is only persisted + counted if
    the email actually went out. A
    failed attempt no longer
    consumes a rate-limit slot, and
    the error now says so and points
    to the server-log WARNING line.
  - Added an in-app email-backend
    diagnostic inside the emergency
    password-login panel (shown only
    when ADMIN_ALLOW_PASSWORD_FALLBACK
    =true): reports whether a Brevo
    key and/or Gmail SMTP creds are
    detected (no secret values
    shown), so a "codes not arriving"
    problem is diagnosable without
    log access. If NEITHER backend
    is configured it says so plainly.
  - No theme/logic changes beyond
    the OTP gate; v2.35.0 dark theme
    untouched.

v2.35.0 (2026-05-20) -- Claude
  - DARK variant of the v2.34.0
    brand reskin. Operator chose
    dark over light for mobile
    readability (OLED, glare, eye
    strain, battery). Kept every
    brand upgrade -- Bricolage /
    Sora / JetBrains Mono fonts,
    orange #FF9E1B accent, rounded
    PILL buttons, soft-shadow cards
    -- but on a dark blue-charcoal
    canvas (#0d1319) with dark
    surfaces (#18212b) and light
    text (#eef1f5 / #c4c9d4). The
    website footer is already dark
    #101820, so this stays on-brand.
  - Text-on-orange (buttons, user
    bubble, badges, live pill) uses
    a fixed dark --on-accent #101820
    so it never goes low-contrast
    when --cb-ink flipped to light.
  - Button hover brightens to
    #ffb347 (was darken-to-#cc7a14
    on light) keeping dark text.
  - Disclaimer box -> dark soft-
    orange alert; brought back faint
    static orange atmosphere glows.
  - Still a pure CSS reskin: no
    logic / HTML / class names
    changed; v2.34.0 light theme was
    never deployed.
  NOTE: cannot render live Streamlit
  here -- visual review after deploy.

v2.34.0 (2026-05-20) -- Claude
  - Y-bump: full VISUAL RESKIN of
    the portal to match the new
    Cosmic Byte LIGHT website brand
    (cb-brand-light.css). Pure CSS
    change -- NO logic, NO HTML
    structure, NO class names were
    altered, so all functionality
    (chat, product picker, photo
    upload, feedback, digest, admin
    OTP login from v2.32-2.33) is
    untouched.
  - Palette: dark #060606 canvas ->
    light #f7f8fa; near-black cards
    -> white #ffffff surfaces with
    1px #e1e4ea lines + soft shadow;
    ink #101820 text; brand orange
    #FF9E1B (was #FFB020).
  - Typography: Rajdhani/Inter ->
    Bricolage Grotesque (display) +
    Sora (body/UI) + JetBrains Mono
    (labels, badges, buttons).
  - Components: angular clip-path
    cut-corner buttons -> rounded
    PILL buttons (radius 100px) with
    hover lift + orange glow; inputs
    radius 8px with orange focus
    ring; chat bubbles on white;
    orange pill scrollbar; light
    cream alert/disclaimer box; the
    dark "gaming" glows replaced by
    a faint static warm atmosphere.
  - Legacy CSS var aliases kept
    (--orange,--bg,--s1,...) mapped
    to the new palette so any stray
    reference still resolves.
  - Inline dark-hex bits (CSV link,
    Raise-a-ticket badge, feedback /
    helper text, disclaimer, footer,
    version stamp) recoloured to the
    light brand by hand.
  NOTE: I cannot render live
  Streamlit here -- visual review
  needed after deploy.

v2.33.0 (2026-05-20) -- Claude
  - Y-bump: admin OTP emails now
    send via BREVO (the
    transactional email service
    already used by the Cosmic
    Byte website and the Reverse
    Pickup portal), with the
    existing Gmail SMTP path kept
    as an automatic fallback.
    Operator-requested — keeps all
    Cosmic Byte email on one
    service.

  Why:
    v2.32.0 delivered the admin
    OTP via Gmail SMTP (the path
    the daily digest already
    used). The operator asked to
    use Brevo instead, since the
    website and the pickup portal
    already run on Brevo.
    Consolidating onto one email
    service simplifies sender-
    domain verification,
    deliverability monitoring,
    and credentials management.

  Implementation:
    send_otp_email() rewritten to
    match the pickup portal's
    Brevo integration exactly
    (app/email_brevo.py
    send_login_code), via the
    Brevo transactional HTTP API:
      POST https://api.brevo.com/v3/smtp/email
      headers: api-key, content-type,
               accept
      json: {sender:{name,email},
             to:[{email}], subject,
             htmlContent, textContent}
      success = HTTP 200/201
    The OTP email is a small clean
    HTML body with the code shown
    prominently, plus a plain-text
    alternative.

  Fallback behaviour (resilience):
    * If BREVO_API_KEY is set -> send
      via Brevo.
    * If the Brevo call fails (non-
      2xx or exception) -> automatically
      fall through to Gmail SMTP.
    * If BREVO_API_KEY is NOT set ->
      go straight to Gmail SMTP (the
      v2.32.0 behaviour).
    This means the switch can never
    break OTP delivery: worst case it
    silently uses the already-working
    Gmail path. The operator gets Brevo
    the moment BREVO_API_KEY is present
    in the environment.

  Env vars (same names as the pickup
  portal, so the values can be reused
  verbatim):
    BREVO_API_KEY    -- Brevo API key.
                        If unset, OTP
                        falls back to
                        Gmail.
    BREVO_URL        -- endpoint
                        (default
                        https://api.brevo.com/v3/smtp/email)
    EMAIL_FROM       -- verified Brevo
                        sender (default
                        no-reply@thecosmicbyte.com)
    EMAIL_FROM_NAME  -- sender display
                        name (default
                        "Cosmic Byte Support")

  Operator action on deploy:
    Add BREVO_API_KEY to the support
    portal's Render environment (the
    same key the website / pickup
    portal use). EMAIL_FROM defaults
    to the already-verified
    no-reply@thecosmicbyte.com sender,
    so no further setup is needed. If
    BREVO_API_KEY is left unset, OTP
    keeps working via Gmail.

  Reused unchanged: the rate limiting,
  whitelist, OTP hashing, verify cap,
  and 8h session cookie from v2.32.0 /
  v2.32.1 are untouched — only the
  email transport changed.

------------------------------------------------------------------------------

v2.32.1 (2026-05-20) -- Claude
  - Z-bump: set the default admin
    OTP whitelist to the
    operator's address,
    ronak.gupta@thecosmicbyte.com
    (was the two support
    addresses). Now the email+OTP
    login (v2.32.0) works
    out-of-the-box on deploy with
    no Render env-var setup
    needed. Additional admins can
    still be authorised by setting
    ADMIN_EMAILS (comma-separated).

------------------------------------------------------------------------------

v2.32.0 (2026-05-20) -- Claude
  - Y-bump: replaced the single
    shared-password admin login
    with EMAIL + ONE-TIME-CODE
    (OTP) authentication, plus
    rate limiting to deter spam
    and bots. Operator-requested
    security hardening of the
    admin panel.

  Why:
    The admin panel was gated by
    a single shared password
    (ADMIN_PASSWORD). A shared
    password is a weak control:
    it can be guessed, shared,
    leaked, or reused, and there
    was no rate limiting on the
    login form, so it was open
    to automated guessing. The
    operator asked for email +
    OTP login with rate limiting.

  What the new flow does:
    1. Operator enters their
       admin email.
    2. If the email is on the
       whitelist, a 6-digit
       one-time code is emailed
       to them (via the existing
       Gmail SMTP path — no new
       email provider needed).
    3. Operator enters the code.
       On success they're logged
       in, and the existing 8h
       HMAC session cookie is
       set (so the
       stay-logged-in behaviour
       is unchanged).

  Security properties:
    * WHITELIST: only emails in
      the ADMIN_EMAILS env var
      can receive a code. A bot
      can't request a code to an
      address it controls.
    * EMAIL-ENUMERATION
      RESISTANCE: the form
      behaves identically for
      whitelisted and non-
      whitelisted emails (same
      messaging, same stage
      transition), so it never
      reveals which addresses
      are valid admins.
    * OTP HASHED AT REST: the
      code is stored as an HMAC
      (keyed by ADMIN_PASSWORD +
      email), never in
      plaintext. A leaked state
      file is useless.
    * SHORT TTL: codes expire
      after 10 minutes and are
      single-use (burned on
      successful verify).
    * VERIFY-ATTEMPT CAP: max 5
      wrong guesses before the
      code is invalidated —
      stops brute-forcing the
      6-digit space.
    * PER-EMAIL SEND LIMIT: max
      3 code requests per email
      per 15 minutes.
    * GLOBAL SEND LIMIT: max 20
      codes sent across all
      emails per 60 minutes
      (defence-in-depth against
      a flood even though the
      whitelist already caps
      targets).

  State storage:
    OTP + rate-limit state lives
    in admin_otp_state.json on
    the persistent disk
    (/var/data), using the same
    pattern + disk lock as the
    digest state. If no
    persistent disk is mounted,
    falls back to an in-memory
    cache_resource store (lost
    on restart, which is fine —
    OTPs and rate-limit windows
    are short-lived). State is
    pruned of expired entries on
    every load so the file stays
    small.

  New env vars:
    ADMIN_EMAILS
      Comma-separated whitelist
      of emails allowed to
      request an admin OTP.
      Defaults to
      "cc@thecosmicbyte.com,
      thecosmicbyte2017@gmail.com"
      if unset, so the panel
      isn't accidentally locked
      out on first deploy.
      RECOMMENDED: set this
      explicitly in Render to
      the exact admin addresses.
    ADMIN_ALLOW_PASSWORD_FALLBACK
      "true" re-enables the old
      shared-password login as
      an emergency break-glass
      (shown as a collapsed
      "Trouble receiving the
      code?" expander). Default
      OFF. Intended for the case
      where email delivery breaks
      and the operator would
      otherwise be locked out.
      Enable temporarily in
      Render env, log in, fix
      email, then disable again.

  Reused, unchanged:
    * Gmail SMTP (GMAIL_SENDER +
      GMAIL_APP_PASSWORD) — the
      same path the daily digest
      uses. send_otp_email()
      mirrors send_email_with_csv().
    * The 8h HMAC session cookie
      (_make_admin_auth_token /
      _verify_admin_auth_token,
      keyed by ADMIN_PASSWORD).
      ADMIN_PASSWORD is still
      used as the cookie + OTP
      HMAC key; it's just no
      longer a login method by
      itself (unless the
      break-glass is enabled).

  New code (all additive except
  the login-gate rewrite):
    * import secrets (for
      cryptographically-secure
      OTP generation).
    * ADMIN_OTP_* constants.
    * _admin_allowed_emails(),
      _otp_memory_store(),
      _load_otp_state(),
      _save_otp_state(),
      _prune_otp_state(),
      _otp_send_allowed(),
      _generate_otp(),
      _hash_otp(),
      send_otp_email().
    * Admin login gate rewritten
      from a one-field password
      form into the two-stage
      email -> code flow, with
      the optional break-glass
      expander.

  Operator action required on
  deploy:
    1. (Recommended) Set
       ADMIN_EMAILS in Render to
       the exact admin email
       address(es).
    2. Confirm GMAIL_SENDER and
       GMAIL_APP_PASSWORD are
       set (they already are —
       the digest uses them).
    3. Leave
       ADMIN_ALLOW_PASSWORD_FALLBACK
       unset (OFF) unless email
       delivery is broken.

  Reversibility:
    Setting
    ADMIN_ALLOW_PASSWORD_FALLBACK=true
    restores the old password
    login alongside OTP. Full
    revert is a git revert of
    this version.

------------------------------------------------------------------------------

v2.31.0 (2026-05-19) -- Claude
  - Y-bump: max_tokens for the
    Anthropic Messages API call
    bumped from 600 to 1500
    (line ~7478). Coordinated
    with discord_bot.py v1.4.0
    (same bump) and cb_kb.py
    v1.10.25 (new Rule 17
    markdown-only / no-HTML
    output format).

  Audit context (2026-05-19,
  ~17:30 IST):
    Customer (Ares Wireless
    dropdown) asked for "all
    possible troubleshoot" for
    a button-registration issue.
    Bot generated a
    comprehensive 4-5 step
    response, hit the
    max_tokens=600 cap mid-
    Step-3, and the truncation
    left the customer with:
    (a) STEP 4 missing
        entirely
    (b) HTML divs visible as
        literal `</div></div>`
        text in the chat
        (the bot was
        generating HTML for
        styling and the
        wrapper's closing
        divs became visible
        when the truncation
        broke the nesting).

  Why 600 was too low:
    A comprehensive multi-
    step troubleshooting
    response with intro,
    clarifying question,
    4-5 STEP blocks with
    sub-bullets, and a
    closing call-to-action
    runs ~450-600 words ≈
    600-800 tokens. The
    600-token cap was at
    the lower edge of
    actual response sizes
    needed for the
    "give all possible
    troubleshoot" type of
    request, leaving zero
    margin and causing
    truncation on
    comprehensive flows.

  Why 1500 (not higher,
  not lower):
    1500 tokens ≈ 1200
    words. Comfortably
    fits 5-6 steps of
    multi-line
    troubleshooting plus
    headroom. Higher
    values (e.g. 4096)
    would be wasteful —
    Cosmic Byte's
    customer questions
    rarely warrant a
    1000-word response,
    and giving the bot
    too much rope
    encourages padding.
    1500 is the
    smallest-safe ceiling.

  Cost impact:
    Output tokens are a
    small fraction of
    total cost. Per the
    post-v1.10.18 cache
    analysis (cache_read_
    ratio 85-95%, daily
    cost ~$10/day), input
    dominates. Bumping
    max_tokens caps the
    OUTPUT side of each
    response — even if
    every response now
    used the full 1500
    tokens (which they
    don't — most are
    100-400 tokens),
    the increase would
    add ~$1-2/day. In
    practice, only the
    "give all possible
    troubleshoot" type
    of comprehensive
    flows approach the
    new limit, so the
    actual incremental
    cost is well under
    $1/day.

  Coordination with
  cb_kb.py v1.10.25:
    The max_tokens bump
    alone is insufficient
    — even with more
    headroom, the bot
    would still generate
    HTML divs that cause
    visual pollution in
    the chat. Rule 17 in
    cb_kb.py v1.10.25
    locks down "markdown
    only, no HTML" so
    the bot stops
    generating divs in
    the first place.
    Together: max_tokens
    bump prevents
    truncation, Rule 17
    prevents the HTML
    leak.

  Coordination with
  discord_bot.py v1.4.0:
    Discord bot has the
    same max_tokens
    setting (MAX_TOKENS
    constant at line
    ~795). Bumped to
    1500 to match.
    Discord also benefits
    from Rule 17 — even
    more strictly than
    the portal, since
    Discord renders only
    markdown and shows
    raw HTML as literal
    text in every case,
    not just on
    truncation.

  Reversibility:
    Single-line change.
    Trivial to revert by
    changing 1500 back to
    600 (or any other
    value).

------------------------------------------------------------------------------

v2.30.0 (2026-05-14) -- Claude
  - Y-bump: switch the Anthropic
    prompt-cache TTL from the
    default 5 minutes to 1 hour.
    Single-line code change inside
    the system-prompt cache_control
    breakpoint construction (line
    ~7378). Zero behavior change for
    customers; this is a cost /
    cache-amortization optimization
    only.

  Background:
    The Anthropic API supports two
    prompt-cache lifetimes:
      - 5-minute TTL (the default):
        cache write costs 1.25x
        base input price; cache
        read costs 0.1x.
      - 1-hour TTL: cache write
        costs 2x base input price;
        cache read costs 0.1x.
    The 5-minute default expires
    quickly enough that during low-
    volume hours (and during rapid
    deploy cycles that invalidate
    the cached prefix), the cache
    writes don't amortize
    efficiently — write
    amortization in the API console
    was sitting at 1.08x
    (essentially "one read per
    write"), which leaves
    significant cost savings on
    the table.
    Operator review on 2026-05-13
    showed cb_kb v1.10.x daily
    cost at $14.14 for 328
    conversations on Claude Haiku
    4.5 ($0.043 per conversation,
    ~Rs 3.58). Modelled cost at
    1-hour TTL with the same
    14-conversations-per-hour
    average is $5-7/day (~Rs 14k-
    19k/month vs current
    Rs 35k/month run-rate).

  Why this is safe:
    1. Pure config change — the
       Anthropic API handles the
       new TTL transparently; no
       SDK upgrade needed, no
       beta header required for
       Claude Haiku 4.5 (1-hour
       TTL is GA for Claude 4.5
       family per docs.claude.com
       /en/build-with-claude/
       prompt-caching).
    2. Cache content does NOT
       change — the same system-
       prompt text is cached; it
       just lives 12x longer
       between writes.
    3. Worst-case downside is
       paying 2x cache-write cost
       on a write that gets only
       one read (still cheaper
       than 5-min cache in that
       scenario? actually
       slightly worse: 2x write
       vs 1.25x write for the
       same single read). But
       the dominant case at
       Cosmic Byte's traffic
       volume (~14 conv/hour
       averaged across the day,
       peaks of 30-40/hour) is
       many reads per write,
       where 1-hour is decisively
       better.
    4. Reversible in one line if
       it causes any unexpected
       issue — change "1h" back
       to default by removing
       the ttl key. Single-block
       cache_control means the
       blast radius is contained.

  Verification path:
    - After deploy, watch the
      API console Caching
      dashboard (console
      .anthropic.com) over
      48 hours.
    - Expected: cache_creation
      tokens drop, cache_read
      tokens stay roughly steady
      (same content cached
      longer), write amortization
      climbs from 1.08x toward
      5-7x.
    - Expected: daily cost on
      the Cost dashboard drops
      from ~$14/day to
      ~$5-7/day at current
      traffic levels.
    - If write amortization
      hasn't improved by
      2026-05-17, investigate
      whether the cached prefix
      is being invalidated by
      something else (e.g. a
      cb_kb.py update, a session
      ID accidentally landing
      in the cached portion of
      the system prompt).

  Coordinated change:
    discord_bot.py v1.3.0 ships
    the same one-line edit on
    its parallel cache_control
    breakpoint (discord_bot.py
    line ~1429). Both files
    must be deployed together
    to apply the change across
    the full support surface
    (portal + Discord bot).
    discord_bot.py and
    support_portal.py reference
    DIFFERENT API call sites
    but use the same cache_
    control pattern; both need
    the ttl update.

  Documentation reference:
    Anthropic prompt caching
    docs:
    https://docs.claude.com/en/
    docs/build-with-claude/
    prompt-caching
    1-hour TTL syntax (current
    GA):
      "cache_control": {
        "type": "ephemeral",
        "ttl": "1h"
      }

v2.29.0 (2026-05-11) -- Claude
  - Y-bump: admin dashboard timestamps
    now display in India Standard Time
    (IST, UTC+5:30) instead of UTC.

  Background:
    Log rows are stored on disk with
    Date/Time fields in the server's
    local timezone (UTC -- the default
    for both the Render container and
    the Hetzner Cloud VPS that hosts
    the Discord bot). The admin dash-
    board was showing those raw UTC
    strings, forcing the operator (in
    Pune) to mentally add 5h30m to
    every timestamp -- annoying and
    a frequent source of "when did
    this actually happen" confusion.

  Fix architecture:
    Conversion happens at the read
    layer (get_merged_log), not at
    each display site. This means:
      - Sort by Date+Time still works
        (IST is monotonic with UTC).
      - Calendar week/month/day
        grouping aligns with IST
        naturally -- a row at 23:45
        UTC on May 11 is now correctly
        grouped under May 12 (IST).
      - Expander labels show IST.
      - CSV export of displayed values
        shows IST.
      - Daily digest aggregation uses
        IST-aligned day boundaries.
      - No per-display-site edits
        required.

  Storage is unchanged:
    The on-disk log file (support_log.
    jsonl) still contains UTC strings.
    This keeps existing log entries
    valid, avoids any migration step,
    and crucially means the Discord
    bot does NOT need a code change
    -- saving an extra bot restart in
    today's already-busy deploy queue.
    Conversion is purely a read-side
    transformation.

  Implementation pieces:
    1. New `IST` timezone constant
       (`timezone(timedelta(hours=5,
       minutes=30))`) at module load.
    2. New `_convert_row_to_ist(row)`
       helper that parses the stored
       UTC `"%d %b %Y %H:%M"` strings,
       attaches a UTC tzinfo, converts
       to IST via `.astimezone()`, and
       writes the IST strings back into
       the row. Idempotent via a
       `_tz_converted` marker so it's
       safe to call repeatedly. Silent-
       fail on malformed rows so one
       bad row can't crash the dash-
       board.
    3. `get_merged_log()` now applies
       this converter to every row
       before returning, on both the
       local-only path and the merged
       local+remote path. Conversion
       happens BEFORE the sort so the
       sort key compares IST values
       consistently across local and
       remote rows.
    4. Imported `timezone` from
       `datetime` (was just `datetime,
       timedelta` before).
    5. Small caption at the top of
       `render_admin()` reading
       "🕒 Timestamps shown in IST
       (UTC+5:30). Storage on disk
       remains in UTC." so the
       operator has a one-line
       reminder of the convention.

  Assumption + caveat:
    Both servers (Render container
    and Hetzner VPS) are assumed to
    be running in UTC -- the cloud
    default. If either ever gets
    moved to a non-UTC timezone (rare;
    would require explicit TZ env var
    or container config), this
    conversion will produce wrong
    values for rows logged from that
    server. The fix is to either set
    the offending host back to UTC or
    change the storage code to use
    `datetime.utcnow()` (or `datetime.
    now(timezone.utc)`) explicitly.
    For now, this is documented inline
    so a future you can spot it
    quickly.

  Verification after deploy:
    The screenshot of the admin
    dashboard showed entries at
    timestamps like "11 May 2026
    10:46" (UTC). After this fix,
    those should show "11 May 2026
    16:16" (IST, 5h30m later). If
    a row shows the wrong-by-5h30m
    time, conversion isn't running.
    If a row shows the wrong-by-
    some-other-offset time, the
    server isn't actually in UTC.

  No changes to:
    - cb_kb.py
    - discord_bot.py
    - Storage format on disk
    - Any read/write code outside
      get_merged_log

  ast.parse before/after.

v2.28.1 (2026-05-11) -- Claude
  - Z-bump: log hygiene. The six module-
    level print() calls used for startup
    banners (version banner, persistent-
    disk OK/WARNING, bot API merge enabled
    /WARNING/disabled) were firing on
    every Streamlit script rerun, not
    just on actual worker-process startup.

  Observed symptom:
    Render log stream showed ~30+ copies
    of the same three startup banners in
    a 75-second window during normal
    concurrent traffic (~1 user action
    every 2.2s). The banners themselves
    are useful on real startup but the
    duplicates were burying real events
    (errors, OOM restarts, deploy
    transitions) under repetitive noise,
    making the logs effectively unusable
    for triage.

  Root cause:
    Streamlit's execution model re-runs
    the entire script top-to-bottom on
    every user interaction. Any plain
    `print()` at module scope therefore
    fires on every rerun, not once per
    process as one might assume. Module-
    level globals reset each rerun too,
    so a simple "did_log = True" flag
    wouldn't work as a guard.

  Fix:
    Added a small helper
    `_log_once_per_process(msg: str)`
    decorated with `@st.cache_resource`,
    placed right after `import streamlit
    as st` so it's defined before any
    module-level print site. The decorator
    caches the function's return value
    across reruns AND across sessions,
    meaning the body (which prints)
    executes exactly ONCE per worker
    process for each unique `msg` string.

    Then routed all 6 startup print
    sites through the helper:
      1. Version banner ("starting up
         — app version X.Y.Z")
      2. Persistent disk OK banner
      3. Persistent disk WARNING (when
         /var/data is not mounted)
      4. Bot API merge enabled
      5. Bot API merge HALF-CONFIGURED
         warning
      6. Bot API merge disabled

  Behaviour:
    Identical at the application level.
    Render logs are now cleaner -- each
    startup banner appears exactly once
    per worker process, then never again
    until the worker is replaced (deploy,
    crash, OOM restart, scale event).

    Side benefit: future OOM restart
    cycles will now show up as distinct
    fresh banner blocks in the logs,
    making them immediately diagnosable
    (today's incident took several
    minutes to identify because the
    legitimate restart banner was lost
    in 30+ duplicate banners from normal
    traffic in the same window).

  Code paths NOT changed:
    The surrounding module-level setup
    code (env var parsing, disk-write
    probe, BOT_API_URL/SECRET reading)
    still runs on every rerun -- that's
    needed to keep module-level globals
    like LOG_FILE_PATH, BOT_API_URL etc.
    in scope for the rest of the script.
    Streamlit's design assumes this is
    cheap, which it is. Only the print
    calls were generating user-visible
    noise, so only the prints were
    moved behind the cache.

  ast.parse before/after.

v2.28.0 (2026-05-10) -- Claude
  - Y-bump: added QUICK_QUESTIONS entries
    for 7 products that were previously
    missing keyed entries and falling
    through to the controller-themed
    "All Products" default. Customer
    landing on any of these product pages
    was being shown irrelevant starter
    chips like "Controller not detected
    in game" and "Button keeps auto-
    pressing", which was both confusing
    and a missed opportunity to surface
    the right starter questions.

  Products added to QUICK_QUESTIONS:
    1. Helios Mouse (mouse) -- inserted
       in the mouse cluster before
       Hypernova Mouse, matching the
       order in PRODUCTS.
    2. CryoCore (USB-only wired headset)
    3. Proteus (dual-input headset --
       USB + 3.5mm)
    4. Immortal (tri-mode wireless
       headset)
    5. CosmoBuds X220 (TWS earbuds)
    6. Cyclone RGB (laptop cooling pad)
    7. Dragonfly (keyboard + mouse combo,
       CB-GKM-19)
    Trailing 6 (CryoCore through Dragonfly)
    appended after Astra at the end of the
    dict, in the same order as their
    appearance in PRODUCTS.

  Question selection method:
    For each product I read the first
    ~18 lines of its KNOWLEDGE_BASE entry
    to identify the actual category and
    distinguishing features, then drafted
    5 starter questions (the standard count
    used elsewhere in the dict) emphasising:
      - the most likely real customer issue
        (e.g. "One earbud not working" for
        TWS, "Mic not working" for headsets)
      - the product-specific feature most
        likely to confuse new customers
        (e.g. "GOD Mode" for CosmoBuds,
        "USB vs 3.5mm" for Proteus)
      - basic onboarding (pairing, software,
        mode switching)

  Coverage check:
    Pre-v2.28.0: 31 of 38 non-"All Products"
    entries in PRODUCTS had QUICK_QUESTIONS
    coverage. Post-v2.28.0: 38 of 38 (full
    coverage). The "All Products" default
    is now only used in its actual intended
    role -- when the customer hasn't
    selected a product yet -- not as a
    silent fallback.

  ast.parse before/after.

v2.27.1 (2026-05-09) -- Claude
  - Z-bump HOT-FIX: the v2.26.0 jump-to-page
    feature broke Prev/Next pagination on
    production. Every Prev or Next click
    raised StreamlitAPIException:
      "st.session_state.<jump_widget_key>
      cannot be modified after the widget with
      key <jump_widget_key> is instantiated."

  Root cause:
    The v2.26.0 implementation tried to keep
    the number_input's displayed value in sync
    with the actual page state by manually
    writing to st.session_state[jump_widget_key]
    inside the Prev/Next button click handlers.
    Streamlit does NOT allow this -- once a
    widget has been instantiated in any prior
    run, its session_state key is "owned" by
    Streamlit and external writes throw
    StreamlitAPIException, even after
    st.rerun(). The previous version's "if
    jump_widget_key in st.session_state:" guard
    prevented the error on the FIRST page-load
    (when the key didn't exist yet) but not on
    subsequent navigations once the user had
    interacted with the input or seen it
    rendered.

    My v2.26.0 changelog had a comment about
    "Streamlit gotcha: widget state takes
    precedence over the value= parameter once
    the widget has been interacted with" -- but
    I picked the wrong fix for that gotcha
    (manually writing to widget state) instead
    of the correct fix (recreating the widget
    with a new key when external state
    changes). My bad on the v2.26.0 review --
    should have caught this in pre-deploy
    testing.

  Fix:
    Replaced the static jump_widget_key with a
    DYNAMIC key that includes the current page
    number:
      jump_widget_key = f"{page_key}__jump_at_p{current_page}"

    When current_page changes via Prev/Next +
    st.rerun(), the widget gets a brand-new key
    that has no prior session_state, so
    Streamlit honours the value=current_page+1
    parameter on first instantiation. No
    manual session_state manipulation needed
    anywhere -- the widget re-renders with the
    correct value automatically because it's
    effectively a "new" widget at the new page.

    Side effect: old widget keys accumulate in
    session_state as the operator paginates
    (one per page visited within a session),
    but this is bounded -- no operator
    paginates more than a few dozen pages per
    session, and Streamlit's session_state is
    cleared on browser tab close. Acceptable
    cost for a clean fix.

    The Prev/Next click handlers no longer
    touch any widget state -- they just update
    page_key and call st.rerun(), and the
    natural widget-recreation handles the
    rest.

  Risk-flagging code from v2.26.0 is unaffected
  by this hot-fix -- only the jump-to-page
  pagination control was broken.
  ast.parse before/after.

v2.27.0 (2026-05-09) -- Claude
  - Y-bump: companion to cb_kb.py v1.8.0 -- new
    product (Cosmic Byte Hypernova Tri-Mode
    Gaming Mouse) added to the QUICK_QUESTIONS
    dict so the in-portal starter-question
    chips render correctly when a customer
    arrives via the Hypernova product page.

  Quick questions added (5, the standard count
  for mouse products):
    - "How to pair the dongle?" -- routes to
      the Hypernova-specific Left+Middle+Right
      mouse buttons + Spacebar pairing combo.
    - "8000Hz polling system requirements" --
      surfaces the i7 9700K / 240Hz / GTX 1080
      / 16GB minimum specs documented in the
      Hypernova manual.
    - "Can I use a fast charger?" -- this is
      the highest-stakes Hypernova-specific
      question (warranty void if damaged by
      fast charger). Surfacing this proactively
      is exactly the kind of thing the
      starter-chip UX is for.
    - "How to charge the spare battery?" --
      Hypernova ships with TWO removable
      batteries; the spare has its own USB-C
      port, which is unusual.
    - "Mouse cursor stuttering at 8000Hz" --
      common-by-construction issue when 8000Hz
      polling is enabled on a PC that doesn't
      meet the manual's minimum specs.

  No code change beyond the dict addition.
  ast.parse before/after.

v2.26.0 (2026-05-09) -- Claude
  - Y-bump: review-risk flagging on the admin
    conversation list + jump-to-page input on the
    pagination control. Two related portal-only
    UX improvements driven by the day's KB-quality
    work.

  Why:
    Today's 15 KB fixes all came from individual
    bad responses Ronak surfaced manually --
    either by random scroll of the admin list, or
    by customer escalation. There's no efficient
    way today to ASK the question "which of the
    last 200 conversations might be problematic?"
    -- the operator has to expand each row and
    judge for themselves. v2.26.0 adds:

  Risk flagging:
    A new `_score_conversation_risk()` helper
    runs at row-render time over each
    (customer_msg, ai_response) pair and applies
    9 heuristics derived from the fabrication
    patterns observed in today's cb_kb.py
    changelog (v1.4.1 Eclipse calibration,
    v1.5.1 Ares Pro back label, v1.5.2 warranty
    advocacy, v1.6.2 Ares dongle, v1.7.0 Ares
    XInput, plus the cross-product Rule #14
    violations).

    The 9 heuristics, with point values:
      H1  Button-combo with timing pattern
          ("Hold X + Y for N seconds")     -> +2
      H2  LED color claim with high specificity
          ("Orange LED = XInput")          -> +1
      H3  Short customer question (<= 4 words)
          + multi-step response (>= 3
          numbered items) - the Rule #14
          violation pattern                -> +3
      H4  Warranty advocacy patterns
          (drafted email subject, coaching
          language, fabricated root causes
          like "inadequate solder joint") -> +3
      H5  Categorical warranty pre-judgment
          ("you'll be covered", "definitely
          a manufacturing defect")
            ... un-hedged                  -> +3
            ... with neutral framing nearby -> +1
      H6  Severity rating language
          ("Severity: HIGH")               -> +2
      H7  Drafted email template (Subject +
          Body within response)            -> +3
      H8  Specific known fabrications by
          exact phrase ("turbo + y for 3
          seconds", etc.) -- regression
          safety net                       -> +4
      H9  Customer-stated framing inconsistent
          with detected product (Ares
          Wireless + "wired USB cable")    -> +2

    Score thresholds and badges:
      0     -> no badge (clean)
      1-2   -> 🟡 (low risk, possibly worth
                 a glance)
      3-4   -> 🟠 (medium, likely worth review)
      5+    -> 🔴 (high, almost certainly
                 review-worthy)

    The badge appears at the START of the row
    label so the operator can scan a long list
    and spot risky rows without expanding each
    one. Inside an expanded row, a "🚩 Flagged
    for review" callout lists exactly which
    heuristics matched, so the operator
    immediately knows which part of the
    response is suspicious.

    A new "Review risk" filter (6th column in
    the existing filter row) lets the operator
    filter to a threshold:
      "All"           - default, show everything
      "🟡+ Any flag"   - thorough review mode
      "🟠+ Medium+"    - daily-triage mode
      "🔴 High only"   - quick spot-check

    Filter is applied AFTER the cheaper exact-
    match filters (date / product / feedback /
    source) so the regex evaluation only runs
    on rows that survived earlier filtering --
    keeps the dashboard responsive even on
    large logs.

  Jump-to-page:
    Replaced the static "Page X of Y" markdown
    indicator in `_render_paginated_rows()`
    with an editable st.number_input. The
    operator can now jump directly to a
    specific page number instead of click-
    spamming Next on long days. The widget
    state is synced bidirectionally:
      - Typing a new page number updates the
        page state.
      - Clicking Prev/Next also updates the
        widget value (otherwise the input
        keeps showing the old page after a
        button click -- known Streamlit gotcha
        where widget state takes precedence
        over the value= parameter once the
        widget has been interacted with).

  Implementation notes:
    - Pure portal-only change. No bot impact.
      No cb_kb.py impact.  Zero cache
      invalidation (the system prompt content
      is unchanged).
    - Risk scoring is idempotent and side-
      effect-free; safe to call repeatedly.
      Pure regex / substring matching, no LLM
      calls. Minor CPU cost per row at render.
    - `re` module added to imports (was not
      previously imported).
    - The known-fabrications list (H8) is the
      "regression safety net": if a fabrication
      we already added a guard for in cb_kb.py
      reappears in production, this heuristic
      will surface it immediately so we know
      the guard isn't holding.

  Tuning notes for future:
    The 9 heuristics + thresholds are tuned
    against today's 5 confirmed-bad responses.
    First few days of use, monitor for:
      - False positives (heuristic flags a
        correct response)
      - False negatives (heuristic misses a
        bad response)
    Adjust point values or add/remove patterns
    based on actual usage. After a week of
    operational data, decide whether to
    promote risk-scoring to server-side at
    log-write time (Tier 2 -- store score in
    log row, faster admin rendering) or to
    AI-meta-evaluation (Tier 3 -- second LLM
    call per response, most accurate but
    adds latency + API cost).

  ast.parse before/after.

v2.25.0 (2026-05-09) -- Claude
  - Y-bump: enable Anthropic prompt caching on the
    Anthropic API call, cutting input cost for the
    system prompt + product knowledge by ~90%.

  Why:
    Ronak flagged that current API spend is high.
    Looking at the call site, every call sent the
    full SYSTEM_PROMPT + product manual slice
    (+ optional third-party brand manual) as fresh
    input tokens -- typically 15-30K tokens of
    identical content per call across many calls.
    Anthropic prompt caching exists exactly for
    this pattern.

  How caching works (no quality impact):
    Anthropic stores the pre-computed key-value
    cache for the cached portion of the input
    server-side. On a subsequent request with
    matching cached content, the model reuses the
    KV cache instead of recomputing it -- but it
    still processes the full input identically.
    Output quality is unchanged. Only the per-token
    input price drops on the cached portion: 0.1x
    base for cache reads, vs 1.25x base for cache
    writes (the one-time write surcharge is
    amortised after ~1.25 reuses).

    Per Anthropic's published pricing rules
    (https://docs.claude.com/en/about-claude/
    pricing): "Cache write tokens are 1.25 times
    the base input tokens price; cache read
    tokens are 0.1 times the base input tokens
    price."

    Per Anthropic's prompt-caching docs, the
    cache covers everything up to and including
    the cache_control breakpoint (tools + system,
    in our case), and persists for 5 minutes
    (ephemeral) -- with the TTL refreshing on
    every cache hit, so an actively-used cache
    stays warm indefinitely.

  Implementation:
    Refactored the api_kwargs construction at the
    customer-message handler:
      - Build the full system text as a string
        first (same logic as before -- SYSTEM_PROMPT
        + knowledge + optional brand manual / web
        search instruction).
      - Wrap that string in a single text content
        block with cache_control set to
        {"type": "ephemeral"}.
      - Pass system as a list of one block (the
        list form is required when using
        cache_control; the bare-string convenience
        form does not support caching).

    The change is purely structural: same model,
    same max_tokens, same content, same messages.
    The only difference is that subsequent calls
    with the same (product, brand) combo within
    the 5-minute TTL will hit the cache.

  Cache hit pattern in production:
    Each unique (product, brand) combo gets its
    own cache entry, keyed by the byte-exact
    content of the system text. Cosmic Byte's
    busy-product calls (Lumora / Stellaris /
    Drakon / Eclipse) will hit the cache often;
    cold products will pay the cache write
    overhead on first call and then hit the cache
    if a second customer asks about the same
    product within 5 minutes.

  Threshold caveat:
    Haiku 4.5 has a 4096-token minimum for
    caching to actually engage. Our system text
    reliably exceeds this for any production
    query, but if it ever falls below the
    minimum the API request still succeeds; we
    just silently pay full price on that one
    call (cache_creation_input_tokens comes back
    as 0 in the response usage object).

  Verifying it's working:
    After this deploy, check console.anthropic.com
    -> Usage. The Cache Read and Cache Write
    columns should both populate. If Cache Read
    stays at 0 across many calls, something is
    wrong (cache key keeps changing -- the most
    common cause is a non-deterministic value
    sneaking into the system text, e.g. a
    timestamp or a randomly-ordered dict).

  ast.parse before/after.

v2.24.6 (2026-05-09) -- Claude
  - Y-bump: per-day pagination on the admin
    conversation list, plus a "Reset pages" button
    and a "Per page" selector. Targeted at the
    long-page complaint that v2.24.4 (since
    reverted) tried and failed to address by
    replacing st.expander with custom buttons.

  Why:
    With 56 conversations on a single busy day,
    the admin dashboard could become a very long
    scroll, especially when several rows were
    expanded simultaneously. Streamlit's
    st.expander does not expose its open/close
    state to the host code, so we cannot enforce
    "only one open" or "collapse all" from Python.
    The only reliable lever we have is rendering
    fewer rows in the first place -- pagination.

  What's new:

  1. PAGE-SIZE SELECTOR (5th filter column):
     "Per page" -> 5 / 10 / 20 / 50. Default 10.
     Lives next to Date / Product / Feedback /
     Source so it is in the natural place an
     operator looks when narrowing a view.

  2. PAGINATION CONTROLS PER DAY:
     New helper `_render_paginated_rows()` wraps
     the existing per-row renderer with Prev /
     Next buttons and a "Page X of Y · showing
     A-B of N" centre-aligned indicator. The
     pagination UI is suppressed when a day has
     fewer rows than the page size, so quiet days
     still render as a single uninterrupted list
     (no Prev/Next clutter when not needed).

     Each day tracks its own current page in
     session_state under the key
     `_admin_page__day__<day_label>`, so paging
     forward in "09 May" does not affect "08 May"
     etc. The flat-view path also paginates
     under `_admin_page__flat`.

     Page state survives reruns (clicking inside
     a row, refresh-data, etc.) so the operator
     does not get bounced back to page 1 by
     normal interactions.

  3. "RESET PAGES" BUTTON in the top action bar
     (next to Refresh data / Sign out): clears
     every session_state key starting with
     `_admin_page__`, which jumps every day's
     pagination back to page 1 in one click.

     The button is honest about what it does NOT
     do: its tooltip explicitly says "Does NOT
     close any expanders you have open". This is
     because once a user has clicked an
     st.expander, its state is internal to
     Streamlit and cannot be programmatically
     reset from the host code. v2.24.4 tried to
     work around this by replacing st.expander
     with a custom button-based accordion; that
     was rejected on visual + performance
     grounds. So instead of pretending we can
     close expanders, we tell the operator
     plainly that they need to click each one
     themselves. With pagination active and a
     sensible page size, this rarely matters
     because the visible row count is bounded.

  Edge cases handled:
    - If page_size shrinks (operator changes
      selector from 50 to 10) and the previously
      stored page is now out of bounds, the page
      is silently clamped back to 0.
    - When a new conversation arrives and changes
      the row count, the pagination indicator
      updates correctly on the next refresh.
    - Per-row widget keys (photo download buttons
      etc.) continue to use the original
      filtered_idx, so they stay stable across
      pagination changes.

  ast.parse before/after.

v2.24.5 (2026-05-09) -- Claude
  - Z-bump: revert v2.24.4. The button-based
    accordion looked wrong and rendered slowly --
    Ronak rejected both immediately on first
    deploy.

  Two problems with v2.24.4:

  (a) VISUAL: each conversation row rendered as a
      Streamlit st.button with use_container_width.
      Streamlit buttons inherit the app's primary
      colour, which for Cosmic Byte is brand
      orange. The result: every row in the admin
      conversation list looked like an orange
      warning / call-to-action button rather than a
      neutral expandable header. Visually
      overwhelming, especially on days with many
      conversations.

  (b) PERFORMANCE: 173 st.button widgets are
      noticeably heavier to render than 173
      st.expander widgets, and every click
      triggered a full-page st.rerun() which
      re-rendered all 173 rows. The end-to-end
      latency on opening any single row became
      unacceptable.

  Fix:
    Restored the original st.expander-based
    rendering (the v2.24.3 behaviour). Multiple
    rows can again be open simultaneously -- this
    is a downside of going back to expanders, but
    it is the trade-off Ronak preferred over the
    orange-buttons-and-slow-page outcome of
    v2.24.4. The "page-too-long when many rows are
    open" concern that motivated v2.24.4 is still
    real; future work will address it via a
    different mechanism (likely pagination per
    day, smarter day-collapse defaults, or a
    "Collapse all" button), NOT by replacing
    st.expander with widgets that have these two
    properties.

  Net effect:
    The admin dashboard's conversation rows behave
    exactly as they did before v2.24.4. The
    accordion state-tracking session_state key
    (`_admin_open_row_key`) is no longer read or
    written; if it ever appears in session_state
    from a stale tab on the v2.24.4 deploy, it is
    harmless (just unused).

  ast.parse before/after.

v2.24.4 (2026-05-09) -- Claude
  - Z-bump: admin conversation list now behaves as a
    true accordion -- only ONE row is expanded at a
    time. Click another row to expand it (auto-
    closing the previously open one); click the
    already-open row to collapse it.

  Why:
    Ronak reported that opening several conversation
    rows on the admin dashboard made the page very
    long -- 173 conversations worth of cumulative
    scroll if he had multiple expanded mid-review.
    He asked for accordion behaviour: at most one
    open at a time.

  Why this needs a real fix (not a config tweak):
    Streamlit's native st.expander allows multiple
    expanders to be open simultaneously and exposes
    no API for the host code to read or override
    the open/close state. Once the user has clicked
    an expander, its state is internal to Streamlit
    and any subsequent reruns cannot collapse it
    from Python code. So accordion behaviour cannot
    be achieved by just passing `expanded=False` to
    st.expander -- that parameter is initial state
    only.

  Implementation:
    Replaced the per-row st.expander in
    _render_admin_conversation_row with a button +
    conditional content block:
      * Track the currently-open row in
        st.session_state._admin_open_row_key (a
        string derived from Session ID + Date +
        Time, content-stable across reruns).
      * Each row renders a full-width button as
        the header. The button label is prefixed
        with ▶ when collapsed and ▼ when expanded
        (visually mirroring Streamlit's native
        expander glyph).
      * Click handler: if the clicked row is
        already open, set the open-key to None
        (collapse). Otherwise, set the open-key
        to this row's state_key (auto-closing
        whichever row was previously open). Then
        st.rerun() to repaint with the new state.
      * Below the button, render the row's content
        (customer message, attached photos, AI
        response, feedback) only if this row is
        the currently-open one. Otherwise return
        immediately.
      * A divider is rendered after the open row's
        content for visual separation from the
        next collapsed header.

    Widget keys for the row buttons include the
    row index `i` for absolute uniqueness, even in
    the unlikely case that two rows share the same
    Session ID + Date + Time. Photo-download
    buttons inside the open row continue to use
    the existing `dl_{i}_{ti}` keys -- unchanged.

    The day / week / month grouping expanders
    above the conversation rows are unchanged --
    those are normal st.expander instances and
    multiple can stay open simultaneously, which
    is the desired behaviour for those (Ronak
    wants to see multiple days within a week
    without having to re-click each time).

  Side benefit:
    With at most one row's heavy content (photos,
    base64-decoded thumbnails) rendered at a time,
    the admin page also gets noticeably lighter on
    days with many image-attached rows.

  ast.parse before/after.

v2.24.3 (2026-05-09) -- Claude
  - Z-bump: actually fix admin getting kicked to the
    password form on every refresh -- v2.24.2 fixed
    the wrong side of the bug.

  Background:
    v2.24.2 added a wait-for-cookies-mount loading
    state to the admin gate, on the theory that
    `_cookies` was None on the first render after a
    refresh and the gate was dropping straight to
    the login form before the iframe had a chance
    to post the saved cookie back. That theory was
    plausible but wrong -- the actual bug is that
    no `cb_admin_auth` cookie was ever being written
    in the first place. So no amount of patience on
    the read side could ever recover an auth that
    was never persisted.

  Diagnosis:
    Confirmed with browser DevTools (Application ->
    Cookies -> ai.thecosmicbyte.com): immediately
    after a successful admin login, the cookie list
    contained `cb_bid` (browser history cookie, set
    elsewhere in the file with no immediate rerun
    after) but did NOT contain `cb_admin_auth`. The
    admin auth cookie set was failing silently every
    time.

  Root cause:
    Race condition between the cookie set and
    st.rerun(). The login success handler does
    three things in order:
        st.session_state.admin_authenticated = True
        _cookie_manager.set(name, token, expires_at)
        st.rerun()
    `_cookie_manager.set()` posts a message via
    Streamlit's component channel to its iframe,
    asking the iframe to write the cookie via
    document.cookie. The set() call returns
    immediately; the actual cookie write happens
    asynchronously on the client. `st.rerun()`
    fires the very next line, telling Streamlit to
    halt and restart the script. The rerun command
    arrives at the client before the iframe has
    had a chance to process the postMessage and
    commit the cookie. The cookie write is lost.

    The cb_bid cookie does NOT have this problem
    because it is set during a normal render with
    no immediate rerun after -- the rest of the
    page renders, control returns to Streamlit's
    render loop, and the iframe gets plenty of
    time to process the message before any further
    instruction arrives.

  Fix:
    Insert `time.sleep(0.5)` between
    `_cookie_manager.set()` and `st.rerun()`. The
    server pauses for half a second; during that
    pause the cookie set message reaches the
    client, the iframe processes it, document.cookie
    is written, and the browser commits the write.
    Then st.rerun() fires and the rerun lands on a
    state where the cookie is actually persisted.
    On a future hard refresh, the CookieManager
    iframe reads the cookie back and admin auth is
    restored cleanly via the existing v2.13.0 path.

    500ms was chosen empirically -- the smallest
    interval observed to work reliably across
    Chrome / Edge / Safari / Firefox. Shorter
    intervals (100-300ms) work most of the time
    but occasionally race on slower client machines
    or under load. The user-visible cost is a half-
    second pause on the Login click, which is
    indistinguishable from normal network latency
    on a click.

  v2.24.2's wait-for-cookies-mount logic is left in
  place. It is now defensive (guards against a
  separate read-side race that could in theory
  occur on slow first-page loads) rather than
  load-bearing, but costs nothing to keep.

  ast.parse before/after.

v2.24.2 (2026-05-09) -- Claude
  - Z-bump: fix admin getting kicked to the password
    form on every hard refresh of the AI page.

  Symptom (reported by Ronak):
    "If I refresh the AI page my admin gets logged out.
    I have to reenter password."

  Root cause:
    The cookie-based persistent admin auth introduced
    in v2.13.0/.1 has a race window on the very first
    render after a hard refresh. The CookieManager
    component (extra_streamlit_components.CookieManager)
    needs ~100ms to mount its iframe and post the
    saved cookies back to the script. During that
    window `_cookies` is None.

    The auth-restore check at the top of the admin
    gate read:

        if not st.session_state.admin_authenticated and _cookies:
            ...validate token, restore auth...

    With `_cookies = None`, the boolean falls through,
    the cookie check is skipped, and the operator
    drops straight to the login form. A few hundred
    ms later the iframe mounts and triggers a Streamlit
    rerun -- which WOULD have restored auth from the
    cookie -- but by then the operator has already
    seen the password prompt and is typing into it.

  Fix:
    Add an explicit "cookies still loading" branch
    above the auth-restore check. If a CookieManager
    exists but `_cookies is None` and we haven't
    waited yet, render an "🔐 Restoring admin
    session..." message and st.stop() -- the iframe-
    mount-triggered rerun lands the script back here
    with `_cookies` populated, and the restore
    succeeds on the second pass.

    Guarded with a `_admin_cookies_waited`
    session_state flag so the wait only happens once.
    Browsers that block the iframe entirely (third-
    party cookies disabled, ad-blocker stripping the
    component, etc.) fall through to the login form
    on the second pass -- graceful degradation, no
    infinite "Restoring..." loop.

    The wait flag is cleared on successful restore
    AND on successful password login, so a future
    sign-out + sign-back-in cycle within the same
    session gets a fresh wait window on the next
    refresh.

    No change to token format, cookie name, cookie
    duration (8h), or the embed_mode skip path.

  ast.parse before/after.

v2.24.1 (2026-05-09) -- Claude
  - Z-bump: docs only. Added DEPLOYMENT section to the
    file's top docstring covering Render setup, current
    env vars, vars that should be deleted post-migration,
    and the GitHub-only deploy flow. Lets future Claude
    sessions answer Ronak's deploy/env-var questions
    without re-deriving the topology from scratch.

  No code change. ast.parse before/after.

v2.24.0 (2026-05-09) -- Claude
  - Y-bump: portal now fetches Discord conversation rows
    from the bot's HTTP API and merges them with the
    local log for admin dashboard / digest views.

  Why:
    Today's migration moved the Discord bot off Render
    onto a Hetzner VPS to escape Render's per-IP rate
    limits with Discord. The portal stayed on Render. Side
    effect: the two services no longer share a filesystem,
    so any new Discord row the bot writes to its own log
    file (/var/lib/cosmic-bot/support_log.jsonl) is
    invisible to the portal's admin dashboard, daily
    digest emails, CSV export, and bulk photo export.

    discord_bot.py v1.1.0 added a small read-only HTTP
    API (GET /log/recent, Bearer-auth) for exactly this.
    This bump consumes it on the portal side.

  What's new:
    * Two new env vars (both optional):
        BOT_API_URL    -- e.g. http://5.223.52.60:8080
        BOT_API_SECRET -- shared secret matching the bot's
                          LOG_API_SECRET. Sent as
                          Authorization: Bearer <secret>.
      If either is unset, the merge layer is a no-op and
      v2.24 behaves exactly like v2.23 (local rows only).

    * `_fetch_remote_discord_rows(force=False, ttl=30)` --
      hits the bot's /log/recent endpoint, caches the
      result for `ttl` seconds. Cached at module level
      via @st.cache_resource, so all Streamlit sessions
      on the same Render instance share one cached fetch.
      Returns the last successful fetch on transient
      failures (network blip, bot restart) -- avoids
      blanking out the admin view on every retry-able
      error.

    * `get_merged_log()` -- returns local rows + remote
      Discord rows, deduplicated and sorted by
      Date+Time. The local row wins on overlap (so any
      pre-migration Discord rows that exist in BOTH
      logs keep whatever feedback the admin set on the
      local copy).

    * Each remote row carries a "_remote": True marker
      so the UI / write-side code can identify rows that
      live on the VPS rather than the local filesystem.

  Where it's used:
    * render_admin() -- iterates get_merged_log() instead
      of get_log() so the admin sees new Discord rows.
    * auto_daily_digest() -- aggregates over the merged
      view so Discord conversations make it into the
      daily emails, CSV, and digest stats.
    * Bulk photo export uses get_merged_log() too, but
      since Discord rows in this codebase don't carry
      attached images (Image Thumbnails always ""), this
      is mostly cosmetic correctness.

  Where it's NOT used:
    * log_conversation() and update_feedback() still use
      get_log() (local cache only). They only ever
      mutate Web rows -- log_conversation appends a new
      Web row, update_feedback updates an existing Web
      row by index. Both correct against local rows.
      Discord rows are read-only on the portal side
      because the in-chat 👍/👎 feedback widgets only
      exist in the Streamlit chat UI (Web channel),
      never on Discord.

  Failure modes:
    * Bot down / unreachable: get_merged_log returns
      local rows + last cached remote rows (which may
      be empty if cold-start). Admin sees a stale view
      until the bot comes back. No crash.
    * Bot returns garbage / wrong schema: rows that
      don't parse get skipped silently; the rest merge
      normally.
    * Wrong / missing secret: bot returns 401, fetcher
      logs a WARNING, returns last cached rows. Admin
      eventually notices missing recent Discord rows;
      operator fixes the secret on either side.

  Security note:
    BOT_API_SECRET is the only thing protecting access
    to your customers' Discord conversations over the
    public internet. Generate a long random value
    (`openssl rand -hex 32`) and never put it in git or
    in chat. The endpoint serves plain HTTP -- the data
    in transit is theoretically eavesdroppable. Putting
    Caddy + Let's Encrypt in front of the bot's port
    8080 is the recommended follow-up; it's an ops
    change with no code change.

v2.23.2 (2026-05-09) -- Claude
  - Z-bump: fixes for several issues found in a code review
    after the v2.23.0/.1 deploy.

  Bug 1: AUTO-DAILY-DIGEST STILL MISSING DISCORD ROWS
    The v2.23.0 fix to make the daily digest see Discord
    conversations set `st.session_state.log = _load_log_from_disk()`
    but then iterated `get_log()`. Those are different objects:
    `get_log()` returns the cache_resource shared list, which the
    Discord bot (separate process) never touches. Net result: the
    digest emails Ronak gets at the end of each day were silently
    dropping every Discord conversation, exactly the symptom
    v2.23.0 claimed to fix.

    Fix: refactored the disk-refresh pattern into a single helper
    `_refresh_cached_log_from_disk()` that mutates the
    cache_resource shared list IN PLACE (clear + extend) so
    every reader of `get_log()` sees the fresh data, and
    iterate that list directly instead of calling `get_log()`
    after the refresh.

  Bug 2: IN-CHAT FEEDBACK COULD LAND ON THE WRONG ROW
    `log_conversation()` returns `len(get_log()) - 1` as the
    row_num, which is then stored on the assistant message as
    `log_idx` and used by the in-chat 👍/👎 buttons. But
    `get_log()` is the stale cache_resource shared list. If any
    Discord row had landed since the portal cold-started, the
    cache was short by N rows relative to disk, so the row_num
    pointed N rows too low. A user clicking 👍 on their own
    answer would actually file feedback against a Discord
    conversation N rows back. Worst case for Ronak: feedback
    analytics would be quietly miscredited.

    Fix: `log_conversation()` now performs the full cycle
    (read disk -> sync cache to disk truth -> append new row to
    cache + disk) under a single `_log_disk_lock` acquisition.
    Two effects:
      (a) Discord rows that arrived since the last sync are
          picked up before we compute this row's index, so the
          row_num always reflects the row's true on-disk
          position.
      (b) Two concurrent web log_conversation calls can no
          longer interleave cache and disk in different orders.
          Previously the cache append was unlocked while the
          disk append was locked, so a different thread
          ordering between the two could leave cache positions
          and disk positions disagreeing -- and a feedback
          click would land on whichever row happened to share
          the cache index. (This race existed in v2.23.1 and
          earlier too, just rare enough to go unreported.)

    Implementation note: factored out a new
    `_load_log_from_disk_unlocked()` helper that does the read
    work without taking the lock, so callers that already hold
    the lock can use it directly. `_load_log_from_disk()` now
    just wraps it with the lock and the load-summary print --
    public API is unchanged.

  Bug 3: CONVERSATION-HISTORY TRIM COULD VIOLATE ROLE ALTERNATION
    The trim `all_msgs[:1] + all_msgs[-(MAX_HISTORY - 1):]` keeps
    msg 0 (always user, holds the KB) and the last 7 messages.
    Conversations always end on a user message (we just appended
    one before sending), so `len(all_msgs)` is always odd at the
    API call. For lengths 9, 11, 13, ... the slice produces two
    consecutive user messages at the head→tail seam, and Anthropic's
    API rejects the call with "messages: roles must alternate".
    Latent bug -- only triggers once a single conversation passes
    8 messages.

    Fix: when trimming, check the role at the head→tail seam and
    drop one message off the front of the tail if it would create
    a same-role adjacency. The trimmed conversation is now at most
    MAX_HISTORY messages and is guaranteed to alternate.

  Bug 4: `_save_history_to_disk` ITERATES STORE OUTSIDE THE LOCK
    The function builds the entries-list from `store.items()`
    BEFORE acquiring `_history_disk_lock`. A concurrent request
    mutating the store (any normal chat turn) trips
    "RuntimeError: dictionary changed size during iteration".
    The broad except swallows it, so customers don't see the
    error -- they just get an occasional silent save failure
    and lose history persistence for that turn.

    Fix: build the entries list inside the `with` block so the
    iteration is protected by the same lock that guards the disk
    write.

  Files changed in this release:
    * support_portal_v2.py (this file)
    * discord_bot.py (small empty-chunk guard in
      `_split_for_discord`; bumped to v1.0.1)

  No behaviour change for the customer-facing chat flow on
  the happy path. Affected paths are the daily digest email,
  in-chat feedback button accuracy, long conversations
  (>8 msgs) hitting the API, and chat history persistence
  under concurrent load.

v2.23.1 (2026-05-08) -- Claude
  - Z-bump: cosmetic fix. The hardcoded human-readable banner on
    line 3 of this file's top docstring still read "app version:
    2.21.0" even though __version__ had been bumped to 2.22.0 and
    then 2.23.0. The startup print at module load (line ~3325)
    uses an f-string with {__version__} so the actual reported
    version was always correct, but anyone opening the file in an
    editor saw "2.21.0" at the very top -- which is exactly what
    Ronak caught.

    The file already has a checklist item at line 46 saying
    "Update 'app version: X.Y.Z' on the title line of this
    docstring." -- I missed that step in both v2.22.0 and v2.23.0.

    Fix: line 3 now reads "app version: 2.23.1" matching
    __version__. No code or behaviour change. Future edits should
    follow the line-46 checklist or this drift will recur.

v2.23.0 (2026-05-08) -- Claude
  - Y-bump because cb_kb v1.1.0 (which we now require) added a new
    product (Immortal headset). Also fixes two bugs that surfaced
    after v2.22.0 went live: the admin dashboard didn't show
    Discord conversations, and the v2.22.0 KB extraction missed
    six dict-mutation entries that the Discord bot couldn't see.

  Bug 1: ADMIN DOESN'T SHOW DISCORD CONVERSATIONS
    Symptom: Ronak filtered admin -> Source = "discord" and saw
    nothing, even though @mentions and #support-channel messages
    were getting AI replies in Discord.

    Root cause: The admin renders from `st.session_state.log`,
    which the portal loads ONCE per browser session via
    _load_log_from_disk(). The Discord bot is a separate process;
    it writes to /var/data/support_log.jsonl with fcntl-locked
    appends but never touches our in-memory log. Result: web rows
    appeared in admin (because log_conversation appends both
    in-memory AND to disk), but Discord rows lived only on disk
    and were invisible in admin.

    Fix: in render_admin() and auto_daily_digest(), re-read the log
    from disk at the top, and update st.session_state.log to match.
    The admin dashboard is now fresh on every render.

    Bonus: also fixed update_feedback() to re-read disk before its
    full-rewrite step. Without that fix, giving feedback on a web
    row would have BLOWN AWAY any Discord rows that landed between
    page-render and feedback-click. (The rewrite reads in-memory ->
    overwrites disk; if in-memory was stale, disk loses data.)

    All three call sites (render_admin, update_feedback,
    auto_daily_digest) now share the same defensive pattern:
       if LOG_FILE_PATH is not None:
           log = _load_log_from_disk()
           st.session_state.log = log
       else:
           log = get_log()  # dev fallback when disk persistence is off

  Bug 2: SIX KB ENTRIES MISSING FROM DISCORD BOT
    Symptom: A Discord user asking about CryoCore / Proteus /
    CosmoBuds X220 / Cyclone RGB / Dragonfly would have gotten a
    generic-knowledge answer instead of the manual-grounded one
    the web portal gives. (Wasn't directly observed yet, found
    while diagnosing Bug 1.)

    Root cause: In v2.22.0 we extracted KNOWLEDGE_BASE from this
    file into cb_kb.py, but the original file had six dict
    mutations AFTER the literal `KNOWLEDGE_BASE = {...}` block:
        KNOWLEDGE_BASE["CryoCore"] = "..."
        KNOWLEDGE_BASE["Proteus"] = "..."
        KNOWLEDGE_BASE["CosmoBuds X220"] = "..."
        KNOWLEDGE_BASE["Cyclone RGB"] = "..."
        KNOWLEDGE_BASE["Dragonfly"] = "..."
        KNOWLEDGE_BASE["All Products"] = ""
    Those mutations stayed in support_portal_v2.py. The web portal
    saw all six (it imports the dict and then mutates it before any
    customer query), but the Discord bot, importing KNOWLEDGE_BASE
    fresh in its own process at startup BEFORE the portal's mutation
    code runs (and from a separate process where module-level state
    is not shared anyway), saw an empty entry for those products.

    Fix: cb_kb v1.1.0 absorbs all six entries into the canonical
    KB definition. This file no longer mutates KNOWLEDGE_BASE — we
    only import it.

  New product (cb_kb side): Cosmic Byte Immortal headset
    Tri-mode (Wi-Fi 2.4GHz / Bluetooth 5.3 / Wired 3.5mm),
    50mm driver, ENC detachable mic, 40hr battery, RGB LED, 20m
    range. URL added to PRODUCT_URLS, full ~9KB manual added to
    KNOWLEDGE_BASE, catalogue updated with a new "Wireless
    Headsets" section, keyword aliases wired up for product
    detection. The KB explicitly flags two manual ambiguities
    (USB-A vs USB-C dongle labelling, and Mode-button gesture
    overloading) so the AI doesn't confabulate -- it tells the
    customer the manual is unclear and to contact support, rather
    than guessing.

  Files changed in this release:
    * support_portal_v2.py (this file)
        - render_admin(): refresh log from disk
        - update_feedback(): refresh log from disk before rewrite
        - auto_daily_digest(): refresh log from disk
        - removed the six KNOWLEDGE_BASE["..."] = "..." mutations
          (now in cb_kb.py)
        - changelog entry added
    * cb_kb.py (cb_kb v1.1.0)
        - PRODUCT_URLS["Immortal"]
        - PRODUCTS list updated
        - KNOWLEDGE_BASE["Immortal"] full manual entry
        - CATALOGUE_HEADSETS updated with wireless section
        - "immortal" keyword alias in both detection tables
        - absorbed the six previously-orphan mutations
    * discord_bot.py: NO CHANGES (no rebuild needed)
    * run.py: NO CHANGES

  No deployment changes needed beyond replacing the two affected
  files. Same env vars, same requirements.txt, same Render config.

v2.22.0 (2026-05-08) -- Claude
  - Y-bump: extracted the entire knowledge-base data layer into
    a new shared module `cb_kb.py` so the new Discord bot
    (discord_bot.py) can import the same data without pulling
    in Streamlit. Single source of truth, no drift risk.

  What moved out of this file (now in cb_kb.py, imported back):
    * PRODUCT_URLS                    (37 product page URLs)
    * KNOWLEDGE_BASE                  (full per-product KB, 32 keys)
    * PRODUCTS                        (dropdown list)
    * SYSTEM_PROMPT                   (~609 lines, all policy blocks)
    * match_product_from_title()      (page-title -> product)
    * THIRD_PARTY_BRAND_MANUALS       (Cosmic Byte's distributor manuals
                                       for Logitech, Razer, etc., 6 keys)
    * CATALOGUE_CONTROLLERS / _MICE / _KEYBOARDS /
      _HEADSETS / _ACCESSORIES / _ALL
    * THIRD_PARTY_BRANDS              (10 keys)
    * THIRD_PARTY_BRAND_URLS          (7 keys)
    * detect_third_party_brand()
    * detect_products_from_message()
    * detect_product_from_message()
    -> ~3553 lines moved. File went from 8874 -> 5350 lines.

  What stayed in this file:
    * Streamlit page setup, CSS, page rendering
    * Disk-persistence layer (/var/data)
    * Admin dashboard + grouping helpers
    * Cookie/session/email/digest logic
    * Customer-facing chat UI
    * The Anthropic API call sites (still consume the
      now-imported SYSTEM_PROMPT and KNOWLEDGE_BASE).

  Standing edit protocol now extends to cb_kb.py:
    * Only Claude edits cb_kb.py (same as this file).
    * Every edit there bumps cb_kb's own __version__
      (started at v1.0.0) and adds a dated CHANGELOG entry.
    * cb_kb.py must pass ast.parse before delivery.

  Discord bot (the actual feature this enables):
    * discord_bot.py is shipped alongside this version.
    * Reads env vars: DISCORD_BOT_TOKEN (required),
      DISCORD_SUPPORT_CHANNEL_ID (= 1502355643233730610),
      DISCORD_GUILD_ID (= 1416742276322955296),
      DISCORD_BOT_REPLY_TO_DMS (default false).
    * Behaviour: replies to @mentions in any channel and to
      every message in the dedicated #support channel.
      DMs are off by default; flip the env var to enable later.
    * Logs to the same /var/data/support_log.jsonl with a new
      Source column ("web" or "discord"). Backwards-compatible:
      old rows without Source are treated as "web".

  Admin dashboard:
    * Added "Source" filter column alongside Date / Product /
      Feedback so Ronak can split web vs discord traffic.

  run.py:
    * Adds a `subprocess.Popen([sys.executable, "discord_bot.py"])`
      BEFORE the existing `os.execvp` into Streamlit, gated on
      `DISCORD_BOT_TOKEN` being set. The subprocess is reparented
      to PID 1 once Streamlit replaces this process; standard
      Linux behaviour, works fine on Render's single-instance
      web service.

  No semantic changes to the AI's behaviour. The KB, system
  prompt, and detection logic are byte-for-byte the same as
  v2.21.0 -- only their location changed.

v2.21.0 (2026-05-08) -- Claude
  - Y-bump: hierarchical Month -> Week -> Day grouping in the
    admin conversation list. Triggered immediately after
    v2.17.0 / v2.18.0 deployed disk persistence: Ronak noted
    "the conversations in the admin page will become very
    large with persistence disk. Can we have it categoried by
    each day, then week, then month? I can click on it to
    open the data?"

  Background:
    Pre-v2.17.0, the conversation log was wiped on every
    Render restart, so it never grew beyond a day's worth of
    chat traffic. The flat list in the admin dashboard was
    fine for that volume.

    Post-v2.17.0 / v2.18.0, the log persists indefinitely.
    18 conversations on day one becomes ~500 in a month and
    several thousand over a year. Scrolling through a flat
    list of all of those becomes unworkable. Hierarchical
    grouping with collapsible sections is the natural fix.

  Design choices:

    1. THREE-LEVEL HIERARCHY: Month -> Week -> Day -> conversation.
       Matches Ronak's request literally ("by each day, then
       week, then month"). Each level shows a count so the
       admin can see at a glance where the volume is.

    2. AUTO-EXPAND THE MOST RECENT PATH: when the dashboard
       loads, the most recent month / week / day are all
       expanded by default. Today's conversations are
       reachable in zero clicks. Older months/weeks/days
       stay collapsed and quiet until the admin clicks in.

    3. SMART FLAT FALLBACK: hierarchical drill-down is
       counterproductive when the dataset is small. The new
       view falls back to the original flat list when:
         (a) The user has selected a specific date in the
             existing Date filter (the filter is already
             doing the job).
         (b) The full filtered set is small (<=30 rows) AND
             all from a single calendar day -- one day's
             worth, fits on a screen, no need to make the
             admin click into a single-day expander to see
             what's already visible.
       Otherwise, the hierarchical view kicks in.

    4. WEEK BOUNDARIES: Monday-to-Sunday weeks (the more
       common convention in India where Cosmic Byte
       operates). Week label format: "Week of 04 May" --
       short, unambiguous.

    5. DAY LABEL INCLUDES WEEKDAY: e.g. "08 May 2026 (Fri)"
       -- saves the admin from having to mentally compute
       which day of the week a given calendar date was.

    6. SAME PER-CONVERSATION RENDER: the existing per-row
       expander UI (customer message, AI response, photo
       thumbnails with download buttons, feedback) is
       UNCHANGED. The grouping is purely a wrapper layer
       on top. So every existing feature -- photo download
       buttons, feedback display, session ID -- continues
       to work identically.

    7. UNDATED ROWS: rows whose Date field can't be parsed
       (corrupted log entry, format drift) are bucketed
       into a synthetic "(Undated)" group at the bottom of
       the hierarchy rather than dropped. Visible to the
       admin so they know corruption exists without losing
       access to the row.

  Code changes:

    1. New helper _group_log_for_admin(rows_with_idx) added
       just above render_admin(). Takes a list of (filtered_idx,
       row) pairs (preserving the original filtered-list index
       so per-row Streamlit widget keys stay stable). Returns
       a sorted nested structure: months -> weeks -> days ->
       (idx, row) pairs, each level reverse-chronological,
       each level annotated with a count for header display.
       Day rows within a day are sorted by Time descending.

    2. New helper _render_admin_conversation_row(idx, r) added
       just above render_admin(). Encapsulates the existing
       per-row UI -- the st.expander, customer message, photo
       grid, AI response, feedback line, plus the photo
       download buttons keyed off the row's filtered index --
       so it can be called from both the flat path and the
       grouped path without duplication.

    3. render_admin() updated:
         - Existing top action bar, filters, metrics, and
           download/email/zip sections UNCHANGED.
         - The conversation list section (previously a flat
           for-loop) now branches:
             * If selected_date != "All dates" -> flat list
               (filter is already narrowing, hierarchy adds
               friction).
             * Else if all rows are from a single date AND
               there are 30 or fewer rows -> flat list (one
               day's worth, fits on a screen).
             * Else -> hierarchical Month/Week/Day expanders,
               with the most recent path auto-expanded.

  Verification: ast.parse OK on Python 3.

  Known minor cosmetic note:
    Streamlit's nested st.expander UI works but stacks
    visually -- 4 levels deep (month/week/day/conversation)
    can look busy when many sections are expanded at once.
    The default-collapsed-except-most-recent strategy keeps
    it manageable for the common case (admin scans recent
    activity, occasionally drills into history).

  Followup notes:
    - Open: backup strategy beyond email digest.
    - Open from v2.16.0: Drakon ML/MR vs L4/R4 software
      label mismatch.
    - Open from v2.15.2: ORDER & SHIPPING POLICIES gap.

v2.20.0 (2026-05-08) -- Claude
  - Y-bump: add REFURBISHED PRODUCTS POLICY to SYSTEM_PROMPT
    after a customer interaction where the AI confidently told
    a customer "Cosmic Byte does not sell refurbished products.
    All products sold on thecosmicbyte.com are brand new" --
    which is FALSE. Cosmic Byte has a Certified Refurbished
    category live on the website with multiple pages of
    listings, in the main site navigation menu, with its own
    documented policy and warranty terms.

  Trigger:
    Customer asked "Warranty in refurbished product". The AI
    responded by denying that Cosmic Byte sells refurbished
    products at all, then implied the customer might have
    been scammed or sold a fake ("If you've purchased a
    product that you believe is refurbished or used, please
    contact our support team immediately"). For a customer
    who legitimately bought from the Certified Refurbished
    category (a real product line on the site), this answer
    would be alarming and incorrect.

  Root cause:
    Same KB-silence hallucination pattern flagged repeatedly
    in v2.12.x, v2.14.x, v2.15.x, and v2.19.0 (BGMI). The KB
    had no info on refurbished products, so the AI
    pattern-matched to a typical e-commerce
    "no-we-don't-sell-that, you've-been-scammed" frame and
    fabricated. Identical failure mode to v2.15.2's invented
    invoice download portal and v2.19.0's invented BGMI
    gamepad support.

  Reality (per Ronak, with the policy text from
  https://www.thecosmicbyte.com/product-category/certified-refurbished/
  verified live):
    - Cosmic Byte sells certified refurbished products under
      a dedicated product category in the main site
      navigation. Multiple pages of listings.
    - Packaging: refurbished products may or may not come in
      the original packaging. Replacement / similar packaging
      is acceptable per Cosmic Byte's published policy. This
      is BY DESIGN -- not a fraud indicator.
    - Condition: products are opened and tested. May have
      minimal or no signs of wear & tear. Will NOT be broken
      or damaged.
    - Warranty: 6-MONTH minimum, supplier-backed. This is
      DIFFERENT from the 1-year warranty on new products. The
      6-month figure is the operative warranty period for
      refurbished, and the 1-year figure should NOT be
      applied.

  Fix shipped in v2.20.0:

  1. NEW: REFURBISHED PRODUCTS POLICY block added to
     SYSTEM_PROMPT (placed near the WARRANTY OVERVIEW since
     warranty differs by product type). The block:
       - Affirms that Cosmic Byte sells certified refurbished
         products and gives the URL.
       - States the packaging policy (may not be original; not
         a fraud indicator).
       - States the condition policy (opened, tested, minimal
         wear, will not be broken or damaged).
       - States the warranty policy (6 months, supplier-backed,
         vs 1 year on new).
       - Provides three conversation flows the AI should
         follow:
           Case A: "Do you sell refurbished?" / "What's the
                   refurbished warranty?" -> share URL +
                   policy.
           Case B: Customer suspects their product is
                   refurbished but believes they bought new
                   -> ASK which category they bought from
                   FIRST, before treating it as fraud.
                   Non-original packaging on a refurbished
                   order is normal; same packaging on a
                   regular-category order is a real concern.
           Case C: Refurbished product has a defect ->
                   standard troubleshooting + warranty path,
                   but using the 6-month period.
       - Lists explicit DO-NOT-SAY items including the exact
         "Cosmic Byte does not sell refurbished products"
         phrase that triggered this fix.
       - Lists explicit DO items: direct refurbished-curious
         customers to the URL, state 6-month warranty
         clearly, treat refurbished as a legitimate product
         line.

  2. WARRANTY OVERVIEW block updated to mention the
     refurbished exception inline ("...except certified
     refurbished products which carry a 6-month
     supplier-backed warranty -- see REFURBISHED PRODUCTS
     POLICY below for full details"). Keeps the block as
     the single answer to "what's the warranty?" while
     pointing at the policy block for the variant.

  Followup notes:
    - Open: backup strategy beyond email digest; Drakon
      ML/MR vs L4/R4 software label mismatch; ORDER &
      SHIPPING POLICIES gap (still open from v2.15.2).

  Verification: ast.parse OK on Python 3.

v2.19.0 (2026-05-08) -- Claude
  - Y-bump: substantive correctness bundle covering THREE
    related issues all surfaced by one customer interaction
    where the AI was asked "does the Ares Pro work on iPad?"
    and then "to play games like BGMI". The AI's responses
    contained multiple compounding errors that would
    directly cost Cosmic Byte sales and trust.

  Triggers (all from the same iPad / BGMI conversation):

    (1) AI told the iPad customer "Gyro is NOT supported on
        iPad -- the motion control only works on PC, not iOS
        devices. This is an Apple limitation, not a controller
        limitation." Two problems:
          (a) The Ares Pro does NOT have gyro hardware at
              all. Confirmed by Ronak: "Ares Pro does not have
              Gyro." The AI was answering "doesn't work on
              iPad" when the truthful answer is "this
              controller doesn't have gyro period -- not on
              iPad, not on PC, not anywhere." Tracked back
              to a wrong CATALOGUE_CONTROLLERS entry that
              listed "gyro" as an Ares Pro feature.
          (b) Even for controllers that DO have gyro
              (Lumora, Drakon, Stellaris, Blitz Tri-Mode),
              when a customer asks about gyro on a
              non-Windows platform, the AI was just saying
              "doesn't work on this platform" -- missing
              the on-the-fly software gyro workaround
              that Ronak flagged: "if gamepad supports
              software you can do on the fly gyro so it
              can work even in unsupported games. Gyro
              will mimic Joystick function once assigned
              in Software." This workaround is documented
              in the Lumora / Drakon / Stellaris / Blitz
              manuals already, but the AI wasn't
              proactively surfacing it for non-Windows
              platform questions.

    (2) Follow-up turn: customer asked "to play games like
        BGMI" on iPad. AI responded "BGMI will recognize
        it as a standard gamepad for button input (aim,
        shoot, move, etc.)" -- which is FALSE. Web search
        confirms: BGMI / PUBG Mobile does NOT natively
        support gamepads on iOS or Android. The Quora /
        Cashify / Amkette product-listing sources are all
        consistent on this. The third-party workarounds
        (Mantis Gamepad Pro, Panda Gamepad Pro) are
        Android-only with rooted devices and risk Krafton
        ban; on iOS / iPad there is no working solution.
        AI fabricated game support from gamepad-shape
        priors -- the same KB-silence hallucination
        pattern flagged repeatedly in v2.12.x / v2.14.x /
        v2.15.x.

    (3) The iPad customer was specifically asking about
        BGMI. The AI's compounded errors meant: customer
        thinks gyro is a workaround that exists on PC but
        not iPad (false -- the Ares Pro has no gyro at
        all), AND BGMI works as a standard gamepad on
        iPad (false -- BGMI doesn't accept gamepads on
        iPad in any way). The customer would have bought,
        plugged in, found nothing worked, and asked for a
        refund. Worse: if they tried Mantis/Panda on
        Android, they could get their BGMI account banned.

  Fixes shipped in v2.19.0:

  1. ARES PRO -- NO GYRO correction:
     - CATALOGUE_CONTROLLERS Ares Pro line: removed "gyro"
       from the feature list. New line correctly omits
       gyro from the feature set. Description updated to
       reflect actual capability.
     - Ares Pro PRODUCT_MANUALS entry: added an explicit
       "GYRO: NONE" section near the top of the manual.
       States clearly that the Ares Pro has NO gyro
       hardware, that this is a hardware fact (not a
       platform limitation), and recommends Lumora /
       Drakon / Stellaris / Blitz Tri-Mode for customers
       who need gyro.
     - Ares Pro "COMMON FAILURE MODES TO AVOID" block:
       added a "Do NOT claim Ares Pro has gyro" rule.
       The catalog was wrong; the manual was right by
       omission. Both now consistent.
     - BUYING GUIDE: kept Ares Pro as "best all-rounder"
       since gyro removal does not change its top-level
       value prop, but customers prioritising gyro now
       get redirected to the gyro-equipped models.

  2. NEW: GAME-SPECIFIC GAMEPAD SUPPORT VERIFICATION POLICY
     block added to SYSTEM_PROMPT (placed near the existing
     CONSOLE COMPATIBILITY RULE since both deal with
     platform / game compatibility claims). The block tells
     the AI:
       - Before claiming a specific game works (or works
         well) with a CB controller, web_search the game's
         current gamepad support status. Don't trust priors;
         mobile-game gamepad support changes and many
         touch-first games have NO native support.
       - If web search confirms support: state confidently
         with the source.
       - If web search confirms no support: state THAT
         clearly, plus any third-party workarounds AND
         their risks.
       - If inconclusive: don't fabricate; recommend the
         customer check the game's official documentation
         or contact support.
       - NEVER fabricate game compatibility -- the BGMI
         "will recognize it as a standard gamepad" line
         is exactly the kind of fabrication that costs
         Cosmic Byte sales.

     Plus an explicit BGMI / PUBG Mobile sub-section with
     actual facts:
       - Does NOT natively support gamepads on iOS or
         Android.
       - Third-party Android apps (Mantis Gamepad Pro,
         Panda Gamepad Pro) work via touch-coordinate
         mapping but require rooted Android, cost money,
         and risk Krafton account ban.
       - On iOS / iPad: no working solution. iOS doesn't
         allow this kind of input-mapping app.
       - Legitimate path for BGMI + controller: PC via
         emulator (BlueStacks / GameLoop / LD Player) --
         the emulator handles input mapping at the OS
         level so the game itself doesn't need to support
         gamepads.
       - Honest answer to "will [CB controller] work for
         BGMI on iPad?" -> NO. Recommend touch controls
         on iPad, or PC + emulator.
       - Honest answer to "will [CB controller] work for
         BGMI on Android?" -> Native: NO. Workaround
         exists with caveats. Recommend PC + emulator.
       - Other potentially-problematic mobile titles
         flagged for verification: Free Fire, Call of
         Duty Mobile, Mobile Legends, Genshin Impact.
         Always web search before answering.

  3. NEW: ON-THE-FLY SOFTWARE GYRO ON NON-WINDOWS PLATFORMS
     POLICY block added to SYSTEM_PROMPT (placed near the
     v2.16.0 MAC COMPATIBILITY POLICY). The block tells
     the AI:
       - When customer asks about gyro / motion control on
         iOS / iPad / Mac / Android, do NOT just say "gyro
         doesn't work on this platform". The honest answer
         is more nuanced and useful.
       - Native gyro on Bluetooth gamepads is generally
         unavailable on iOS / iPad (MFi protocol limit),
         limited on macOS, varies on Android.
       - WORKAROUND -- ON-THE-FLY SOFTWARE GYRO: a real CB
         differentiator. Explained step by step:
           1. Configure on Windows via Cosmic Byte software
              -- assign gyro to LEFT or RIGHT joystick.
           2. Setting persists in onboard memory.
           3. Pair to iPad / Mac / Android via Bluetooth.
           4. Gyro now drives joystick movement on the new
              platform.
           5. Works in any game that supports gamepad /
              joystick input.
       - Confirmed controllers with this feature: Lumora,
         Drakon, Stellaris, Blitz Tri-Mode (manuals
         describe it explicitly).
       - EXPLICITLY NOT in this list: Ares Pro (no gyro
         hardware at all -- see fix #1 above), Ares
         (Tri-Mode), Ares Wired, Ares Wireless, Nexus,
         Eclipse, Starforge -- these models do not have
         gyro and / or do not have on-the-fly software
         gyro; the workaround does not apply.
       - Caveats: requires one-time Windows access for
         setup; the destination game must support gamepad
         / joystick input (loops back to the BGMI
         policy -- if the game doesn't accept gamepads
         at all, the gyro workaround can't help).
       - WHAT NOT TO SAY:
           * "Gyro is NOT supported on iPad" without
             checking if the controller has on-the-fly
             gyro -- this loses sales.
           * Promise the workaround works without
             confirming the controller is on the
             confirmed list.
           * Claim the workaround makes BGMI / Free Fire
             / etc. playable on iPad -- the limit there
             is the GAME, not the gyro.

  Followup notes:
    - The AI's iPad / BGMI response also said "Vibration
      works, but you can't adjust it via iPad. You'd need
      to configure vibration settings on a Windows PC ...
      using the Cosmic Byte software, and those settings
      carry over to iPad use." This part was actually
      reasonable per the v2.16.0 MAC COMPATIBILITY
      POLICY. Not changed in this version.
    - Open from earlier: backup strategy beyond email
      digest; Drakon ML/MR vs L4/R4 software label
      mismatch; ORDER & SHIPPING POLICIES gap.

  Verification: ast.parse OK on Python 3.

v2.18.0 (2026-05-08) -- Claude
  - Y-bump: persist customer-facing chat history to disk so a
    customer's previous thread is restored on revisit even
    after a Render redeploy. Triggered immediately after
    v2.17.0 was deployed: Ronak tested by sending a message,
    closing the tab, and reopening, and was surprised that
    the thread didn't restore. v2.17.0 had only persisted the
    admin-facing conversation log; the customer-facing chat
    history (the cookie-keyed in-memory store from v2.12.0)
    was still server-ephemeral by the v2.10.x design. v2.18.0
    extends disk persistence to cover that store too, since
    we now have the disk infrastructure.

  Background:
    The portal has TWO independent stores. v2.17.0 made (1)
    persistent. v2.18.0 makes (2) persistent.
      (1) Admin conversation log (admin dashboard, daily
          email digest, support records). File:
          /var/data/support_log.jsonl. Done in v2.17.0.
      (2) Per-(browser_id, product) chat history. When a
          customer comes back to the portal, their previous
          thread is rehydrated from this store via the
          cb_bid cookie. File: /var/data/chat_history.json
          (new in v2.18.0).

    Without v2.18.0, every time Render redeployed, every
    customer's open chat thread vanished. With v2.18.0, the
    thread is still there. 7-day expiry from v2.12.0 is
    preserved -- expired entries get dropped on both load
    and the existing _purge_expired sweep.

  What this version does NOT do (still ephemeral, by intent):
    - Image attachments are still stripped from history
      before storage (same as v2.12.0 -- _strip_images_for_history
      replaces image payloads with an inline placeholder). The
      original image bytes do NOT go to disk; only the customer's
      text + an "[image attached in original message]" note. This
      keeps the file small and avoids storing potentially-sensitive
      raw uploads to disk indefinitely.
    - Cross-device continuity (same customer on a different
      browser sees the same thread) is OUT OF SCOPE. The cookie
      is per-browser by design. Cross-device would need a
      server-side identity / login system, which the portal
      doesn't have.
    - Streamlit session state for the active session.

  Code changes:

  1. New constant HISTORY_FILE_PATH added to the v2.17.0 disk
     persistence block. Set to {PERSISTENT_DATA_DIR}/chat_history.json
     when the disk is mounted; None otherwise. Co-located with
     LOG_FILE_PATH and DIGEST_STATE_PATH so all on-disk file
     paths live in one place.

  2. The startup "persistent disk OK" log line updated to mention
     both stores so the operator can see at a glance that v2.18.0
     persistence covers both.

  3. New helpers in the chat history section:

       _history_disk_lock -- separate threading.Lock from the
         conversation log lock. Different files, independent
         locks; a chat-history rewrite shouldn't block a
         conversation-log append (or vice versa).

       _load_history_from_disk() -- reads the JSON file once on
         cold start. Format is {"entries": [{"bid", "product",
         "messages", "updated_at"}, ...]}. Tuple keys are
         reconstructed from the bid+product fields. Expired
         entries (older than HISTORY_EXPIRY_DAYS) are dropped
         on load -- same eviction policy as the in-memory
         _purge_expired. Malformed entries are skipped with a
         counter print, not raised; corruption in one entry
         shouldn't lose every other customer's chat. Returns
         {} on cold-start-with-no-file, parse failure, or if
         the disk isn't mounted.

       _save_history_to_disk(store) -- atomic full-rewrite
         (tmp + os.replace) under the lock. Datetimes are
         serialised via .isoformat(). No-op if disk not mounted.

  4. get_history_store() now rehydrates from disk on cold
     start (same @st.cache_resource pattern as get_shared_store
     in v2.17.0). Disk read happens once per Render instance
     lifetime; subsequent reads are served from RAM.

  5. _save_history() now calls _save_history_to_disk(store)
     after the in-memory mutation. Every chat turn = one disk
     write. At realistic volume (~100 active browsers, ~2MB
     file) this is a few-millisecond rewrite -- well within
     SSD bandwidth.

  6. _clear_history() now calls _save_history_to_disk(store)
     after dropping entries. Covers both the per-product clear
     and the full-browser-id clear paths.

  7. _purge_expired() now calls _save_history_to_disk(store)
     ONLY when something was actually evicted. Preserves the
     "no-op when nothing to do" pattern so a quiet page load
     doesn't cause a disk write.

  Test plan (for Ronak):
    1. Open https://ai.thecosmicbyte.com, send a message,
       close the tab.
    2. Trigger a Render redeploy (Manual Deploy or push any
       small change).
    3. After redeploy, reopen the same browser to the same
       product page.
    4. Expected: the previous thread re-appears.
    5. Bonus: also check the admin dashboard -- the message
       should still be there too (v2.17.0 path).

  Caveats:
    - Pre-v2.18.0 in-memory chat history will be lost on the
      deploy that adds this. From the next conversation
      onward, history persists.
    - Race window: if Render restarts mid-write (between
      tmp file write and os.replace), the live file is
      either the old version OR the new version, never a
      partial-write. os.replace is atomic on POSIX. So
      restart safety is fine; we may lose at most the last
      message that hadn't yet completed its write.
    - Disk size projection: 7 days * 100 browsers/day *
      2 products * 10KB = ~14MB worst-case at current
      volume. The 1GB disk attached in v2.17.0 has 70x
      headroom. No size action needed.

  Followup notes:
    - Open from v2.17.0: backup strategy beyond daily email
      digest (e.g. periodic rsync to S3).
    - Open from v2.16.0: Drakon trigger sensor tech still
      unspecified; Drakon ML/MR vs software's L4/R4 label
      mismatch.
    - Open from v2.15.2: no general ORDER & SHIPPING
      POLICIES section in the KB.

  Verification: ast.parse OK on Python 3.

v2.17.0 (2026-05-08) -- Claude
  - Y-bump: persist the conversation log to disk so it
    survives Render restarts and redeploys. Triggered by
    Ronak: "Lets add disk to render so we can store all
    reponses. Else with every start it disappears."

  Background:
    Until now, the conversation log lived only in the
    in-memory shared store (@st.cache_resource). Across
    Render redeploys (which happen on every code push) and
    Render's periodic restarts, the log was wiped. The
    daily email-digest CSV partially compensated -- emails
    persist -- but anything logged today and not yet
    digested was lost on the next deploy. The v2.10.x
    decision to keep the log server-ephemeral was made
    when Cosmic Byte wasn't yet on a Render plan that
    supports persistent disks. That has now changed.

  What's persisted in v2.17.0:
    - Conversation log (every row from log_conversation):
      Date, Time, Session ID, Product, Customer Message,
      AI Response, Feedback, Feedback Note, Image
      Thumbnails (base64), Client IP.
    - Daily digest "last sent date" -- so a redeploy
      mid-day doesn't trigger a duplicate digest send.

  What's NOT persisted (still ephemeral, by design):
    - Per-(browser_id, product) chat history. This
      remains intentionally server-ephemeral as decided
      in v2.10.x -- it's a UX nicety for in-session
      rehydration, not a record of customer interactions.
      Could be migrated to disk in a future version if
      desired; not in scope for v2.17.0.
    - Streamlit session state for the current request.
    - Admin auth (already restart-safe via signed cookie
      from v2.13.0; no disk needed).

  Code changes:

  1. Import threading (added). Used for a module-level
     Lock that guards all disk reads/writes so concurrent
     Streamlit reruns can't interleave writes (an issue
     mainly for rows with image thumbnails > 4KB, where
     POSIX append-mode atomicity is no longer guaranteed).

  2. New constants and helpers placed just above
     get_shared_store():

       PERSISTENT_DATA_DIR -- env var CB_DATA_DIR with
         default "/var/data" (Render's standard mount
         path for persistent disks). Can be overridden
         for local dev or alternative mount points.

       _disk_persistence_enabled() -- checks that the
         data dir exists and is writable. If both true,
         disk persistence is on. Else, the portal runs
         with in-memory-only logging and prints a LOUD
         startup warning so the operator knows the disk
         isn't mounted.

       LOG_FILE_PATH -- {data_dir}/support_log.jsonl
         (None if disk not mounted).
       DIGEST_STATE_PATH -- {data_dir}/digest_state.json
         (None if disk not mounted).

       _load_log_from_disk() -- reads the JSONL log file
         line by line. Skips corrupted lines with a
         warning rather than failing the whole startup.
         Returns [] if the file doesn't exist (cold
         start with new disk).

       _append_log_to_disk(row) -- atomically appends a
         single row as one JSON line, under the lock.
         No-op if disk not mounted.

       _rewrite_log_to_disk(all_rows) -- writes the full
         log to a tmp file then os.replace()s it onto
         the real path. Used when an existing row is
         updated (feedback). Atomic on POSIX. No-op if
         disk not mounted.

       _load_digest_state() / _save_digest_state(date)
         -- small JSON file that holds last_digest_date
         so a same-day redeploy doesn't re-send the
         digest.

  3. get_shared_store() now rehydrates from disk on
     cold start. The @st.cache_resource decorator means
     this runs once per Render instance lifetime --
     loaded into memory, then served from RAM for all
     subsequent reads. Disk reads happen ONLY on cold
     start; runtime reads stay fast.

  4. log_conversation() now also calls
     _append_log_to_disk(row) right after appending in
     memory. The on-disk log and in-memory log stay in
     lockstep.

  5. update_feedback() now calls _rewrite_log_to_disk(log)
     after mutating the in-memory row. Feedback is
     comparatively rare (one event per conversation),
     so the full-rewrite cost is negligible at our
     volume (<10K rows ~ <50MB rewrite, milliseconds).

  6. auto_daily_digest() now calls _save_digest_state()
     after sending the digest, so the timestamp survives
     restarts.

  7. Startup print now states whether disk persistence
     is on or off, so the Render deploy log shows
     immediately whether the disk is mounted correctly.

  Render dashboard side (NOT a code change -- Ronak
  does this in the Render UI):

    a) Open the Render service for the support portal.
    b) Settings -> Disks -> Add Disk.
    c) Configure:
         Name: cb-support-data (or anything descriptive)
         Mount Path: /var/data
         Size: 1 GB (more than enough for years of logs
                even with image thumbnails; can grow
                later if needed)
    d) Save. Render will restart the service with the
       disk mounted.
    e) Verify: check the Render deploy log for the
       "[support_portal_v2] persistent disk OK at
       /var/data" line on next startup. If you see
       "WARNING: persistent disk NOT mounted" instead,
       the disk wasn't picked up and persistence is
       still off -- check the mount path matches.

  Caveats / things to know:
    - Render persistent disks lock the service to a
      single instance (no horizontal scaling). The
      portal already runs single-instance, so this
      changes nothing in practice.
    - Persistent disks require a paid Render plan
      (Starter or higher) -- not free tier.
    - Render does NOT auto-backup persistent disks.
      The daily email digest already provides a
      partial backup (yesterday's CSV emailed daily);
      that's still in place. For deeper backup, a
      future version could rsync the JSONL to S3 or
      similar -- not in scope for v2.17.0.
    - Existing in-memory log on the deploy that adds
      this IS NOT migrated. v2.17.0's first startup
      with disk = empty log on disk; from there
      forward, logs persist. This is fine because the
      pre-v2.17.0 log was already going to be lost on
      this deploy anyway.

  Followup notes:
    - Open: chat history persistence (separate scope,
      not done here).
    - Open: backup strategy beyond daily email digest
      (e.g. periodic rsync of /var/data to S3).
    - Open from v2.16.0: Drakon trigger sensor tech
      still unspecified; Drakon ML/MR vs software's
      L4/R4 label mismatch.
    - Open from v2.15.2: no general ORDER & SHIPPING
      POLICIES section in the KB.

  Verification: ast.parse OK on Python 3.

v2.16.0 (2026-05-08) -- Claude
  - Y-bump: substantive multi-item correction bundle covering
    Drakon joystick tech, Drakon package contents, and a new
    cross-product Mac compatibility policy. Triggered by
    Ronak's direct feedback after reviewing an AI Mac
    compatibility response that incorrectly told a customer
    the Cosmic Byte Ares is "not officially supported on
    Mac".

  Triggers (three issues bundled per Ronak's message):
    (1) AI told a customer "the Cosmic Byte Ares is primarily
        designed for Windows PC and Android -- unfortunately,
        native Mac support is not officially supported by
        Cosmic Byte". Per Ronak: ALL CB Bluetooth controllers
        DO work with Mac for basic gamepad use (just no
        Cosmic Byte software / drivers for Mac). The AI's
        answer was a worse version of the truth -- pessimistic
        and likely to lose a sale. The KB had no centralised
        Mac compatibility policy for controllers, only
        per-mouse / per-keyboard mentions, so the AI
        defaulted to "not supported".
    (2) Ronak confirmed Drakon has TMR joysticks, NOT Hall
        Effect. This resolves the contradiction flagged in
        v2.15.4's followup notes (the Drakon manual's
        "JOYSTICK CALIBRATION (TMR)" header was correct all
        along; the Hall Effect matrix and several
        cross-references were wrong). The product page URL
        itself contains "tmr-joysticks" -- confirming the
        manual was right and the matrix was wrong.
    (3) Ronak indicated Drakon comes with more accessories
        than the existing PACKAGE line listed. Per the
        official product images: 6 swappable joystick tops
        in 3 styles (short ridged concave, tall ridged
        concave, smooth dome) -- not "2 extra" as the manual
        had it. Two pre-installed plus four spare in the
        case = six total in three style pairs.

  Fixes shipped in v2.16.0:

  1. Drakon now correctly classified as TMR joysticks across
     ALL references in the file:
     - Hall Effect / TMR matrix line: "Drakon: Hall Effect
       joysticks (older, pre-TMR generation)" rewritten to
       "Drakon: TMR joysticks (confirmed by Cosmic Byte;
       product page URL contains 'tmr-joysticks'). Trigger
       sensor type not specified in the Drakon manual --
       Drakon has a 3-position physical trigger lock for
       digital / mid-analog / full-analog modes; if a
       customer asks specifically about trigger sensor tech,
       offer to confirm with support."
     - Blitz Tri-Mode KEY FEATURES JOYSTICKS line: removed
       Drakon from "main advantage over Lumora / Drakon
       (both Hall Effect)". TMR is no longer an advantage
       over Drakon -- both Blitz and Drakon have TMR.
       Updated to "main advantage over Lumora (which has
       Hall Effect joysticks, not TMR)".
     - PRODUCT COMPARISON GUIDANCE Drakon vs Lumora line:
       updated. Drakon now wins on TMR joystick precision
       AND RGB granularity (7 zones with up to 8 keyframes
       vs Lumora's 5 zones with preset animations) AND
       dragon artwork. Lumora wins on macro count (4 vs 2),
       button mapping flexibility (gamepad/keyboard/mouse
       vs gamepad-only), replaceable accessories scope
       (joystick tops + D-pad covers vs Drakon's joystick
       tops + D-pads + face plates -- different set), and
       trigger flexibility (analog/digital switchable
       triggers vs Drakon's 3-position physical lock).
     - CATALOGUE_CONTROLLERS Drakon line: "Hall Effect
       joysticks" -> "TMR joysticks". Description expanded
       to surface package contents (carrying case, charging
       dock, swappable face plates / joystick tops / D-pads).
     - CATALOGUE_CONTROLLERS BUYING GUIDE: "Best joystick
       precision (TMR)" list now includes Drakon alongside
       Blitz Tri-Mode and Stellaris 2nd Gen. "Distinctive
       RGB design" line kept Drakon (it already won there).

  2. Drakon manual updated:
     - PACKAGE line corrected: "2 extra joystick tops" ->
       "6 swappable joystick tops in 3 styles (short ridged
       concave / tall ridged concave / smooth dome) -- 2
       pre-installed on the controller, 4 spare in the
       case". Magnetic top covers / face plates clarified
       as "3 magnetic face plates (plain black / doodle
       artwork / dragon artwork)".
     - NEW KEY FEATURES summary block added near the top
       of the Drakon manual (mirroring Lumora and Blitz
       structure). Surfaces: TMR joysticks; 3-position
       physical trigger lock; 2 dedicated macro buttons
       (ML / MR -- note: software displays them as L4 / R4,
       still flagged as a future cleanup); 7-zone RGB with
       up to 8 keyframe animations; 6-axis gyro with native
       Bluetooth gyro mode plus on-the-fly software gyro;
       6 swappable joystick tops + 2 D-pads + 3 face
       plates; charging dock + carrying case included;
       1000Hz polling on wired/2.4GHz; tri-mode connectivity;
       600mAh battery 8-20 hours. Helps the AI answer
       "what's special about Drakon?" and surface Drakon
       in cross-product comparisons.

  3. NEW: MAC COMPATIBILITY POLICY block added to
     SYSTEM_PROMPT (placed near the INVOICE POLICY /
     WARRANTY OVERVIEW area since it is a cross-product
     policy block, not per-product manual content). The
     block states:
       - All Cosmic Byte Bluetooth controllers work on Mac
         for basic gamepad use. Pair via Bluetooth from
         macOS Bluetooth settings; controller appears as
         a standard gamepad in any game that supports
         standard gamepad input.
       - There is NO Cosmic Byte software / driver for
         macOS. Software-only features (custom button
         mapping, software RGB customisation, firmware
         updates via the Cosmic Byte software, software
         deadzone / anti-deadzone configuration) are
         WINDOWS-ONLY.
       - DO NOT tell a customer "this CB Bluetooth
         controller does not work with Mac". It does --
         just without advanced configuration.
       - Wired-only or older 2.4GHz-dongle-only models
         (older Ares wired-only batch, Nexus, etc.) --
         most work plug-and-play via USB on Mac for basic
         gamepad input but software is Windows-only;
         direct customers to test plug-and-play first.
       - Specifically called out as Mac-via-Bluetooth-OK:
         Lumora, Drakon, Stellaris (Gen 1 + Gen 2), Blitz
         Tri-Mode, Ares (Tri-Mode), Ares Pro, Ares
         Wireless, Eclipse, Starforge, Nexus (wired,
         plug-and-play), Quantum, Stratos Xenon. Anything
         with Bluetooth in this catalog works for basic
         gamepad use on Mac.
       - Closing: "If the customer's primary need is
         software-driven configuration on Mac, recommend
         they use the controller in basic gamepad mode and
         configure on a Windows machine first if possible
         -- onboard profiles persist between platforms."

  Followup notes:
    - Resolved: the v2.15.4 followup flag about the Drakon
      manual saying "JOYSTICK CALIBRATION (TMR)" while the
      matrix said Hall Effect. Matrix is now updated to
      TMR; manual was always correct.
    - Still open: the v2.15.4 followup about the Drakon
      manual MACRO section saying "ML/MR" while the Drakon
      software shows the buttons labeled "L4/R4". Likely a
      software display label vs button label mismatch;
      worth Ronak's confirmation before touching. Noted in
      the new Drakon KEY FEATURES block as a flag.
    - Still open: the v2.15.2 followup gap (no general
      ORDER & SHIPPING POLICIES section). Separate sweep.
    - Still open: Drakon trigger sensor tech is not
      specified anywhere in the file. The Drakon manual
      describes only the 3-position physical trigger lock,
      not the underlying sensor type. The new TMR matrix
      entry for Drakon explicitly says trigger sensor type
      is unspecified; if Ronak confirms (Hall Effect?
      TMR? Standard?), a Z-bump can patch it.

  Verification: ast.parse OK on Python 3.

v2.15.4 (2026-05-08) -- Claude
  - Y-bump pretending to be a Z (substantial KB fix bundling
    multiple manual updates and a new SYSTEM_PROMPT block).
    Triggered by two real customer interactions:
    (1) Customer with Blitz Tri-Mode asked if Lumora would be a
        better future upgrade. AI made TWO factual errors:
        (a) Falsely claimed Ares Pro has TMR joysticks.
        (b) Mis-positioned Lumora as a downgrade from Blitz
            Tri-Mode, only comparing joystick tech and missing
            all of Lumora's actual differentiating features.
    (2) Earlier customer interactions had surfaced AI confusion
        about Lumora's joystick tech, which traced back to a
        bug in the Hall Effect matrix.

  Root causes:
    - Hall Effect matrix line for Lumora was WRONG: it stated
      "Lumora: standard joysticks (no Hall Effect on Lumora)"
      while the Lumora product manual itself correctly listed
      Hall Effect joysticks + Hall Effect analog/digital
      switchable triggers. The matrix and the manual contradicted
      each other, and the AI was getting confused. Per Ronak's
      direct confirmation and the actual Lumora software /
      hardware: Lumora has Hall Effect joysticks (NOT TMR) and
      Hall Effect analog/digital switchable triggers.
    - Blitz Tri-Mode manual incorrectly listed "Macro programming"
      as a key feature. Per Ronak's confirmation: Blitz Tri-Mode
      has NO dedicated macro buttons. The existing "MACRO" section
      in the manual described a Turbo-button-based sequence
      recording feature, which is real but should not be called
      "macro" since Blitz has no dedicated macro buttons.
    - Blitz Tri-Mode also was implicitly assumed to have RGB and
      replaceable joystick tops / D-pad covers in cross-product
      comparisons. Per Ronak: Blitz has NONE of these.
    - The AI was inferring "newer / App Support label / current
      generation = TMR joysticks" — a synthesis error. Sensor tech
      varies across current-gen products (Lumora and Ares Pro
      are current-gen with App Support but have Hall Effect, not
      TMR; Stellaris 2nd Gen and Blitz Tri-Mode have TMR).
    - The AI was performing single-dimension product comparisons
      ("Blitz has TMR therefore Blitz is better than Lumora")
      instead of multi-dimensional comparisons that would surface
      Lumora's actual strengths.

  Fixes shipped in v2.15.4:

  1. Hall Effect matrix corrected. Lumora line updated to:
     "Lumora: Hall Effect joysticks + Hall Effect analog/digital
      switchable triggers (confirmed by Cosmic Byte). Lumora is
      NOT TMR despite being a current-generation product with
      software / 'App Support' — do not infer TMR from generation
      or positioning."

  2. Lumora manual KEY FEATURES section rewritten as a
     comprehensive accurate feature list. Now surfaces:
     - 4 dedicated macro buttons (ML/MR/LK/RK, 32 inputs each)
       — explicitly contrasted with Stellaris/Drakon (2 macros)
       and Blitz Tri-Mode (0 macros).
     - Full button mapping flexibility — gamepad, keyboard, OR
       mouse mapping. Lumora-exclusive among current CB
       controllers.
     - 6 replaceable joystick tops (3 styles) and 2 replaceable
       D-pad covers (square/diamond + faceted disc).
     - Cloak RGB design — controller appears solid black when
       RGB is OFF, reveals skull/gear artwork when RGB is ON.
       Distinct from Stellaris transparent variant.
     - 5 individually-colorable RGB zones with 5 animations,
       brightness/speed sliders, granular toggles.
     - 4 onboard profiles, switchable on the controller via
       M + Right Joystick Up/Down.
     - Independent per-grip vibration intensity.
     - Per-stick deadzone, anti-deadzone, Radial Trace.
     - Per-trigger deadzone, anti-deadzone.
     - 6-axis gyro with on-the-fly software customisation.

  3. Blitz Tri-Mode manual KEY FEATURES section rewritten:
     - Removed "Macro programming" claim. Replaced with
       explicit "MACRO BUTTONS: NONE" with recommendation to
       point macro-needing customers at Lumora/Drakon.
     - Added "RGB LIGHTING: NONE" with same redirect.
     - Added "REPLACEABLE JOYSTICK TOPS / D-PAD COVERS: NONE"
       with same redirect.
     - Clarified TRIGGERS as Hall Effect ANALOG only (not
       analog/digital switchable like Lumora).
     - Clarified BUTTON MAPPING as gamepad-to-gamepad ONLY
       (no keyboard/mouse mapping like Lumora).
     - Listed full software customisation surface: Initial/Max
       range sliders for sticks/triggers, Raw mode, Swap, etc.
     - Surfaced gyro robustness as a real Blitz strength.
     The existing MACRO section in the Blitz manual was renamed
     to TURBO SEQUENCE RECORDING and now explicitly states this
     is a Turbo-button feature, not dedicated macro buttons.

  4. PRODUCT COMPARISON GUIDANCE block added to SYSTEM_PROMPT
     (placed after the HALL EFFECT / TMR VERIFICATION GUIDE).
     Five rules:
     (1) Always consult the Hall Effect / TMR matrix.
         Do NOT infer joystick tech from generation /
         positioning / "App Support" label / software
         availability. Newer doesn't mean TMR. Examples
         called out: Lumora and Ares Pro are current-gen
         with software but Hall Effect (not TMR);
         Stellaris 2nd Gen and Blitz Tri-Mode have TMR.
     (2) Compare across MULTIPLE dimensions: joystick tech,
         trigger tech, macros, RGB, button mapping, replaceable
         accessories, gyro, vibration, profiles, design,
         polling, connectivity. Single-axis comparisons miss
         actual customer-relevant tradeoffs.
     (3) Do NOT default to "newer = better". Many CB
         cross-product comparisons are SIDE-GRADES with
         different strengths. Specific guidance for
         Lumora vs Blitz Tri-Mode and Drakon vs Lumora.
     (4) When asked "what's the best CB controller?",
         do NOT pick. Ask what the customer values, then
         recommend based on stated priorities.
     (5) Do NOT invent feature comparisons. If unsure, say
         so and offer to look up — do NOT guess.

  Verification: ast.parse OK on Python 3.

  Followup notes:
    - The Drakon manual still says "JOYSTICK CALIBRATION (TMR)"
      while the Hall Effect matrix says Drakon has Hall Effect
      joysticks. This contradiction was NOT touched in this
      version — flagged for a future cleanup version once
      Ronak confirms which is correct.
    - The Drakon manual MACRO section says "ML/MR" while the
      Drakon software shows the macro buttons labeled "L4/R4".
      Likely just a software display label vs button label
      mismatch; not touched in this version. Worth confirming
      with Ronak.

v2.15.3 (2026-05-08) -- Claude
  - Z-bump: add HALL EFFECT / TMR VERIFICATION GUIDE block to
    SYSTEM_PROMPT after a real customer interaction where the
    AI gave a workable but suboptimal answer to "how do I
    confirm my Ares has Hall Effect joysticks?".

  Trigger:
     Customer wanted to verify Hall Effect status without
     opening the controller and without waiting for support.
     The AI proposed a "stress test then recheck for drift"
     methodology, which is partially valid but has known
     gaps (brand-new potentiometer joysticks pass the test,
     producing false negatives). The AI also did not surface
     the simpler back-label check, which is faster and more
     reliable.

  Reality (per Ronak, from Cosmic Byte's own testing):
     - Hall Effect and TMR joysticks on Cosmic Byte
       controllers show 0-2% circularity error on gamepad
       testing tools (max for same-model units, tested by
       the Cosmic Byte team).
     - Potentiometer joysticks typically show 10-20% error,
       especially after some use.
     - 2026 batch back labels of Hall Effect / TMR products
       mention "Hall Effect" or the relevant sensor type
       directly, providing a 5-second physical check that
       requires neither opening the controller nor running
       any software.

  Fix: New "HALL EFFECT / TMR VERIFICATION GUIDE" block
  added to SYSTEM_PROMPT (placed immediately after the
  existing Hall Effect quick-reference matrix since both
  cover the same topic). The block tells the AI:

    1. ALWAYS suggest the back-label / packaging check FIRST.
       Fastest, no software needed, no risk to the unit.
    2. If the customer wants software-based confirmation:
       direct them to https://hardwaretester.com/gamepad and
       describe the THREE specific tests:
         (a) Resting drift — 0-2% for Hall Effect / TMR;
             5-20% for potentiometer.
         (b) Corner accuracy — Hall Effect / TMR consistently
             hit close to 100% in all 4 corners; potentiometer
             often falls short (95-98%) with corner-to-corner
             variation.
         (c) Smoothness — Hall Effect / TMR shows smooth
             transitions on slow movement; potentiometer often
             shows stepped or jittery values.
    3. Caveats explicitly listed for the AI: brand-new
       potentiometer joysticks may show low drift initially;
       drift develops with use over weeks/months; resting
       drift and corner accuracy are MORE diagnostic than
       aggressive stress testing.
    4. What NOT to suggest:
       - DO NOT tell customers to open the controller — voids
         warranty, risk of damage.
       - DO NOT lead with the stress-test-then-recheck
         methodology as the primary test (false negatives
         on new units).

  Verification: ast.parse OK on Python 3.

v2.15.2 (2026-05-08) -- Claude
  - Z-bump: add INVOICE POLICY block to SYSTEM_PROMPT after a
    real customer interaction where the AI invented a
    self-service invoice download portal that does not exist.

  Trigger:
     Customer asked "how to download invoice" (All Products
     context). The AI confidently walked the customer through
     visiting "https://track.thecosmicbyte.com/", entering
     order number + email, and "downloading the invoice"
     from a non-existent self-service page. Same KB-silence
     hallucination pattern as v2.12.1 (Raptor), v2.12.2
     (Blitz dock), v2.14.0 firmware-updater, v2.14.1 Gen 1
     LED, and v2.15.1 Eclipse/Starforge software.

  Root cause:
     "How to download invoice" is a generic e-commerce
     question. The KB has no section covering order-management
     or invoice/shipping policies — only product manuals.
     With no information available, the AI pattern-matched to
     typical e-commerce flows (Amazon-style "View Order ->
     Download Invoice button") and fabricated a URL that
     sounded plausible.

  Reality (per Ronak):
     - Orders shipped through the Cosmic Byte website
       generate invoices automatically.
     - Customers receive the invoice via EMAIL once the order
       is shipped, and again on delivery.
     - Customers also receive a HARDCOPY of the invoice with
       the product (inside the package).
     - There is NO online invoice download portal. Customers
       cannot self-serve download an invoice from any URL.

  Fix:
     New INVOICE POLICY block added to SYSTEM_PROMPT (placed
     near the WARRANTY OVERVIEW section since both are
     cross-product policy content rather than per-product
     manual content). Block states the three facts above
     explicitly and tells the AI:
       - DO NOT invent a self-service download URL.
       - DO NOT direct customers to a "track.thecosmicbyte.com"
         invoice page or any other invoice download URL.
       - If customer hasn't received the email, suggest
         checking spam/promotions, confirming the email
         address on the order, and contacting support to
         have it resent.
       - Hardcopy is always inside the product package — if
         customer says they didn't receive a hardcopy, that's
         a packaging issue and should be raised with support.

  Followup gap (offered, not shipped):
     The KB has no general "ORDER & SHIPPING POLICIES" section.
     This means the AI is currently underdetermined on:
       - Order tracking (where does the customer track? does
         the website have an order tracker, or is it via a
         shipping partner like Shiprocket?)
       - Returns and refunds (process, timeline, eligibility)
       - Shipping speed expectations (delivery windows, regions)
       - Cancellation policy
       - Coupon/discount policies beyond ONLINEPAY
     Each of these is a future invention waiting to happen.
     Ronak should consider a sweep of order/shipping policies
     when convenient (separate from product manual sweep).

  Verification: ast.parse OK on Python 3.

v2.15.1 (2026-05-08) -- Claude
  - Z-bump: correct an incorrect claim shipped in v2.15.0
    affecting Eclipse and Starforge.

  Trigger:
     Customer asked how to update Eclipse firmware. The portal
     (with v2.15.0 just deployed) walked the customer through
     downloading "the Cosmic Byte companion software" and
     using its firmware-update option. WRONG — Eclipse and
     Starforge do not have any PC companion software at all.

  Root cause (my fault, not the AI's):
     When Ronak originally clarified Eclipse and Starforge in
     the v2.15.0 prep, he said: "Eclipse and Starforge also
     support Keylinker app for mobile for button mapping. No
     firmware update for these using keylinker." That was
     accurate. I assumed the unstated half ("if not Key Linker,
     then it must be the standard PC-software path") instead
     of asking. Same failure mode I keep flagging in the AI
     itself: filling a gap with a plausible synthesis instead
     of confirming.

  Reality (Ronak confirmed):
     - Eclipse and Starforge have NO PC companion software at
       all. Single-generation products. No "App Support" back
       label distinction. All controller configuration (RGB,
       turbo, vibration, macros, calibration) is done via
       gamepad button shortcuts on the controller itself.
     - Key Linker mobile app (iOS/Android) on these two
       controllers handles BUTTON REMAPPING ONLY. No firmware
       updates via Key Linker either.
     - Firmware updates: MANUAL file path. If/when a firmware
       update exists for these products, it is posted on
       thecosmicbyte.com (downloaddrivers section or the
       product page) along with instructions. Customer
       downloads the file and applies it manually following
       the on-page instructions. There may not always be a
       firmware update available — customer should check the
       website periodically if needed.

  Fixes:

  1. Eclipse manual: removed the false "firmware via companion
     software" block. Replaced with accurate statement: no PC
     software exists; firmware updates are manual via website
     when available. Key Linker scope (iOS/Android, button
     remapping only) preserved.

  2. Starforge manual: same fix as Eclipse.

  3. SYSTEM_PROMPT firmware rule: restructured to recognise
     four product categories rather than one rule with two
     exceptions:
       - Category A: Products with companion PC software
         ("App Support" generations) → firmware via software,
         wired USB.
       - Category B: Products with manual-file firmware path
         → customer goes to website, downloads file when
         available, follows on-page instructions. Examples:
         Eclipse, Starforge, Ares Pro Gen 1, older Ares
         family models.
       - Category C: Products with mobile-app firmware path
         → Stellaris Gen 1 only (Key Linker via Bluetooth).
       - Category D: Products without any user firmware
         updates → most basic / passive products.
     This makes the actual product taxonomy explicit instead
     of the AI inferring it from scattered exception phrasing.

  4. Stellaris failure-modes block: bullet about Key Linker
     scope updated again to be precise — Eclipse and
     Starforge use Key Linker for BUTTON REMAPPING ONLY (NOT
     firmware), Stellaris Gen 1 uses Key Linker for both,
     and the platform is iOS/Android (mobile-only).

  Verification: ast.parse OK on Python 3.

v2.15.0 (2026-05-08) -- Claude
  - Y-bump: KB sweep across all 36 product manual entries to find
    and fix the same hallucination patterns that produced
    v2.12.1 (Raptor), v2.12.2 (Blitz dock), v2.14.0 (Stellaris
    rewrite + universal firmware rule), and v2.14.1 (Stellaris
    Key Linker scope). Sweep was triggered after the v2.14.1
    Gen 1 LED-via-Key-Linker bug demonstrated that the same
    failure pattern was likely present elsewhere.

  Sweep methodology:
     Scanned every manual entry for four patterns -- "sold
     separately" without confirming current availability,
     "check website" without confirming the page exists,
     app/tool name references without scope boundaries, and
     multi-generation products without explicit ASK-FIRST
     guidance. Produced a triage report with answers
     requested from Ronak. Ronak responded with definitive
     answers, which this changelog entry implements.

  ──────────────────────────────────────────────────────────────
  CHANGE 1 -- SYSTEM_PROMPT: UNIVERSAL FIRMWARE RULE updated
  ──────────────────────────────────────────────────────────────
  Discovered (per real customer interaction history): the v2.14.1
  rule "no separate firmware updater tool ever exists" is too
  sweeping. There is one more legitimate exception:

  - Ares Pro Gen 1 (no "App Support" back label, older model
    without companion software) -- firmware is updated MANUALLY
    via a separate standalone firmware file from
    thecosmicbyte.com. The customer downloads the file and
    applies it manually. This is the only currently-sold
    product line where this manual-firmware-file path applies.

  The rule is updated to explicitly include this as a second
  exception alongside Stellaris Gen 1 (Key Linker mobile app).

  Also added: "App Support" back-label check guidance. Three
  product lines (Ares Pro, Stellaris, Blitz) have current-gen
  models with companion software vs older models without.
  AI is now instructed to ask the customer to check the back
  label for "App Support" text when firmware/software questions
  involve any of these three products.

  ──────────────────────────────────────────────────────────────
  CHANGE 2 -- Stellaris failure-modes block: Key Linker scope updated
  ──────────────────────────────────────────────────────────────
  v2.14.1 said "Key Linker is Stellaris Gen 1 only." That is
  incorrect. Eclipse and Starforge ALSO use the Key Linker
  mobile app -- but only for button remapping, NOT for firmware
  updates. (Stellaris Gen 1 uses Key Linker for both button
  remap AND firmware updates -- that's unique to Gen 1.)

  Updated the Stellaris failure-modes bullet covering Gen 2 and
  Key Linker to read accurately: Key Linker is used by Stellaris
  Gen 1 (button remap + firmware), Eclipse (button remap only),
  and Starforge (button remap only). It is NOT used by current
  Stellaris (Gen 2), Ares family, Blitz family, mice, or
  keyboards.

  ──────────────────────────────────────────────────────────────
  CHANGE 3 -- ARES PRO entry: ASK-FIRST + firmware contradiction fix
  ──────────────────────────────────────────────────────────────
  The Ares Pro entry contained a direct contradiction: line 2614
  said "do NOT use any other firmware files" while lines 2617-2619
  said older non-App-Support models DO use a separate standalone
  firmware file. Ronak confirmed: older models DO use a separate
  manual firmware file path. The contradiction was on the
  "current/Gen 2" side -- that line was correctly absolute for
  Gen 2 only.

  Restructured Ares Pro entry similar to the Stellaris v2.14.0
  treatment:
    - ASK-FIRST guidance at top (current Ares Pro vs Gen 1 older
      model, distinguished by "App Support" back label).
    - Section for current Ares Pro (App Support label) -- software
      handles config and firmware. The firmware update is done
      THROUGH the software, not as a separate file.
    - Section for Ares Pro Gen 1 (no App Support label) -- no
      software; firmware update is a manual file download from
      thecosmicbyte.com; customer should contact support if they
      cannot find the right file for their model.
    - Common failure modes block: do not tell Gen 1 customers to
      use software (it does not work for them); do not tell
      Gen 2 customers to download a separate firmware file
      (their firmware is in the software).

  ──────────────────────────────────────────────────────────────
  CHANGE 4 -- Eclipse and Starforge entries: KeyLinker scope clarified
  ──────────────────────────────────────────────────────────────
  Eclipse line 3081 and Starforge line 3134 said "KeyLinker app
  available for advanced customisation" without specifying scope.
  Customer asking about firmware update on Eclipse/Starforge
  could be told to use Key Linker (wrong -- Key Linker on these
  controllers does NOT update firmware; it only handles button
  remapping).

  Updated both entries to clarify:
    - Key Linker mobile app on Eclipse and Starforge handles
      BUTTON MAPPING ONLY.
    - Firmware updates on Eclipse and Starforge follow the
      universal rule (companion PC software, wired USB).
    - Do NOT direct customers to Key Linker for firmware on
      these products.

  ──────────────────────────────────────────────────────────────
  CHANGE 5 -- STRATOS XENON + QUANTUM: dongle URL added
  ──────────────────────────────────────────────────────────────
  Stratos Xenon manual mentioned "wireless dongle (sold
  separately)" without a URL. Same exact phrase pattern as the
  Blitz dock bug pre-fix. Confirmed by Ronak: the dongle IS
  currently sold and the URL is
  https://www.thecosmicbyte.com/product/cosmic-byte-stratos-xenon-gamepad-dongle-for-pc-gamepad-not-included-black/.
  ALSO confirmed: the SAME dongle works for the Quantum
  controller -- so the Quantum manual now documents this as
  well.

  ONLINEPAY (10% off online payments) applies to the dongle
  the same as any other purchase. AI is told this explicitly so
  it does not invent a separate coupon.

  ──────────────────────────────────────────────────────────────
  CHANGE 6 -- MICE: macOS support stated explicitly
  ──────────────────────────────────────────────────────────────
  Several mouse entries (Velox, Aether) said "check website for
  macOS" or "Windows-primary, check website" -- the exact
  "check website" pattern that triggered the Raptor download
  hallucination. Per Ronak: ALL Cosmic Byte mice work on macOS
  for basic plug-and-play use, but there is NO dedicated macOS
  software for any mouse. Software-only features (custom DPI
  beyond presets, button remapping, macros, polling rate
  adjustment, custom RGB) are Windows-only.

  Updated affected entries (Velox, Aether, and any others with
  ambiguous phrasing) to state this explicitly. AI is told not
  to direct macOS users to any "macOS software page" -- it does
  not exist.

  ──────────────────────────────────────────────────────────────
  CHANGE 7 -- ASTRA: switch compatibility stated precisely
  ──────────────────────────────────────────────────────────────
  Astra entry's "Confirm on thecosmicbyte.com before purchasing"
  guidance for switch compatibility was vague. Per Ronak: Astra
  works with 3-pin AND 5-pin mechanical switches (Cherry MX,
  Gateron, Kailh, Outemu in either pin format). It does NOT work
  with Optical switches (Trinity uses optical -- different
  socket). It does NOT work with Magnetic switches.

  Replaced the "confirm on website" wording with this explicit
  list.

  ──────────────────────────────────────────────────────────────
  CHANGE 8 -- DRAGONFLY: separate software clarified
  ──────────────────────────────────────────────────────────────
  Dragonfly manual mentioned "(separate software for keyboard
  and mouse)" without explaining where to find each. Updated to
  state explicitly: the Dragonfly downloads page on
  thecosmicbyte.com lists Dragonfly Keyboard software and
  Dragonfly Mouse software as two separate entries; download
  both if the customer wants to configure both peripherals.

  ──────────────────────────────────────────────────────────────
  CHANGE 9 -- ARES (basic), ARES WIRED, ARES WIRELESS: ASK-FIRST
  ──────────────────────────────────────────────────────────────
  These three Ares-family products all have a 2026 batch (Hall
  Effect joysticks + analog triggers, possibly with newer
  features) and an older batch (standard joysticks, 125Hz on
  basic Ares). The manuals describe both batches but do not
  formally tell the AI to ask the customer which batch they
  have before answering. Added ASK-FIRST guidance at the top
  of each entry.

  Hint to identify: 2026 batch generally has 1000Hz polling and
  Hall Effect; older batch has 125Hz and standard sensors.
  Customer can also check the back label or product page for
  "Hall Effect" mention.

  ──────────────────────────────────────────────────────────────
  CHANGE 10 -- ARES WIRELESS: missing warranty section restored
  ──────────────────────────────────────────────────────────────
  The Ares Wireless entry ended without a warranty section
  (the entry just stopped after the disconnections
  troubleshooting). Added a warranty section consistent with the
  rest of the Ares family.

  ──────────────────────────────────────────────────────────────
  CHANGE 11 -- SYSTEM_PROMPT: "Pro Controller" Bluetooth name guidance
  ──────────────────────────────────────────────────────────────
  Multiple Cosmic Byte controllers pair as "Pro Controller" via
  Bluetooth in their respective Gyro / Switch-protocol modes
  (Stellaris Gen 1 in PC mode, Lumora in PC Gyro mode, possibly
  others). If a customer asks about "Pro Controller" appearing
  in their Bluetooth list without context, the AI previously had
  to guess or ask vaguely.

  Added explicit guidance: "Pro Controller" is the Bluetooth
  name used by multiple Cosmic Byte controllers in Nintendo
  Switch-compatible (Gyro / NS) Bluetooth mode. Replicates the
  Switch Pro Controller protocol so Gyro works like a Switch
  controller. NOTE: triggers are NOT pressure-sensitive in this
  mode (analog triggers act as digital). If a customer mentions
  "Pro Controller" without specifying which product they own,
  ask which Cosmic Byte controller they have before answering.

  ──────────────────────────────────────────────────────────────
  CHANGE 12 -- SYSTEM_PROMPT: WARRANTY GUIDANCE
  ──────────────────────────────────────────────────────────────
  Confirmed by Ronak: all Cosmic Byte products carry 1-year
  warranty against manufacturing defects. The warranty period
  for an individual product is printed on the MRP label on the
  product packaging. AI is told this explicitly so it can guide
  customers who ask about warranty periods generally.

  ──────────────────────────────────────────────────────────────
  Verification: ast.parse confirms the file parses on Python 3.

v2.14.1 (2026-05-08) -- Claude
  - Z-bump: tighten the Stellaris Gen 1 / Gen 2 boundary in
    KNOWLEDGE_BASE["Stellaris"]. Real customer interaction
    revealed two boundary gaps in the v2.14.0 rewrite.

  Trigger:
     Customer asked "How do I change LED in Stellaris Gen 1?"
     The AI walked the customer through using the Key Linker
     mobile app to change LED color. WRONG. Key Linker on
     Gen 1 is for button remap + firmware updates only --
     RGB lighting on Gen 1 is controlled exclusively via
     gamepad button shortcuts (SELECT + D-pad Left to cycle
     modes, SELECT + D-pad Right to switch single colors,
     etc.). The AI also did not ask the customer about black
     vs transparent variant before answering, which the
     ASK-FIRST guidance specifically requires for RGB
     questions.

  Root cause:
     The v2.14.0 Gen 1 section said "Key Linker handles
     firmware" without explicitly saying what Key Linker
     does NOT handle. The AI synthesised "Gen 1 has no PC
     software, Key Linker is the only mobile app mentioned,
     therefore Key Linker is the way to do anything on
     Gen 1." Same KB-silence-fills-with-plausible-fiction
     pattern as v2.12.1 (Raptor), v2.12.2 (Blitz dock),
     v2.14.0 firmware-updater.

  Fixes:

  1. Gen 1 section: Key Linker scope now stated explicitly
     as "button remap + firmware update ONLY". The exact
     phrase "RGB and lighting on Gen 1 are NOT done through
     Key Linker -- use gamepad shortcuts" added in two
     places (lighting subsection and Key Linker subsection)
     so neither path can be reached without seeing the
     boundary. Added a step-by-step "HOW TO CHANGE LED
     COLOR ON GEN 1" procedural block so the AI has explicit
     steps to recite rather than synthesising from scattered
     shortcut references.

  2. Gen 2 section: explicit "Gen 2 does NOT support Key
     Linker -- Key Linker is Gen 1 only" line added, to
     prevent the inverse error (telling a Gen 2 customer
     to use Key Linker because that's how the AI saw
     Stellaris-and-mobile-app paired in the KB).

  3. ASK-FIRST GUIDANCE: variant question for RGB topics
     promoted from "ask if the answer would differ" to
     "ALWAYS ask before answering any RGB / lighting
     question on Stellaris", because the variant-difference
     (transparent has the outer ring) is essentially always
     material to a complete answer, and the previous
     softer phrasing let the AI skip the ask.

  4. COMMON FAILURE MODES TO AVOID block: two new bullets
     covering the Key Linker scope boundary and the variant-
     ask requirement.

  Verification:
     ast.parse on Python 3 confirms file parses. Pure KB
     content edit, no UI/data-flow changes.

v2.14.0 (2026-05-08) -- Claude
  - Y-bump: Stellaris knowledge-base restructure + universal
    firmware-update rule + duplicate-key bug fix. Three things
    bundled because they were discovered together while addressing
    a customer interaction where the AI invented a fictional
    "Stellaris 2nd Gen Firmware Updater" tool with a /downloaddrivers/
    URL.

  Trigger:
     A real Stellaris 2nd Gen support session in which the AI
     fabricated a non-existent firmware updater download and walked
     the customer through using it. Same failure pattern as v2.12.1
     (Raptor "available software" -> AI invented download URL) and
     v2.12.2 (Blitz dock "sold separately" -> AI invented coupon
     codes and accessory product URL). KB silence on a specific
     mechanism -> AI fills the gap with plausible-but-fictional
     detail.

  ──────────────────────────────────────────────────────────────
  FIX 1 -- KNOWLEDGE_BASE["Stellaris"] DUPLICATE-KEY BUG
  ──────────────────────────────────────────────────────────────
  The KNOWLEDGE_BASE dict had TWO "Stellaris" entries: the full
  manual at line 2065 (~95 lines) and a near-empty stub a few
  hundred lines later containing only "[Already defined above]"
  plus a single Bluetooth-polling-rate paragraph. Python dict-
  literal "last wins" semantics meant the stub silently
  overwrote the full manual. For however long this duplicate
  has existed, live customers have been getting an almost-empty
  Stellaris KB injected into the system prompt. Discovered by
  Claude Code during code review of the v2.14.0 prep work.

  Fix:
     Stub deleted. The stub's only unique content (Bluetooth
     polling rate detail) was already present at lines 2090-2094
     of the full manual, so the deletion is purely subtractive.
     KNOWLEDGE_BASE["Stellaris"] now resolves to the single
     restructured full manual entry described in FIX 2.

  ──────────────────────────────────────────────────────────────
  FIX 2 -- STELLARIS MANUAL ENTRY: Gen 1/Gen 2/transparent variant
  ──────────────────────────────────────────────────────────────
  The previous Stellaris entry was effectively Gen-2-only and did
  not document Gen 1 (discontinued but still under warranty for
  some customers) or the transparent variant (which has an
  additional outer RGB ring around the body that the black variant
  does not have). The entry was also organized as one flat block,
  which made it impossible for the AI to know when to ask
  clarifying questions vs. when to answer directly.

  New structure of KNOWLEDGE_BASE["Stellaris"]:
    - VARIANT/GENERATION ASK-FIRST guidance at the top
    - CURRENT STELLARIS (was "Gen 2") -- default; the AI assumes
      this unless customer signals otherwise. TMR joysticks,
      magnetic triggers, Gyro (Bluetooth-only), Analog/Digital
      trigger switch, 1000Hz wired/2.4G + 125Hz BT, multi-platform
      PC/Android/iOS/macOS, companion software, all the existing
      Gen 2 detail reorganized into a clean section.
    - LEGACY STELLARIS GEN 1 -- discontinued; warranty support
      only. Magnetic joysticks + magnetic triggers, NO Gyro, NO
      companion software (firmware via "Key Linker" mobile app
      over Bluetooth), 3 RGB modes only (vs Gen 2's 4), physical
      mode switch on back (Android/WIN PC/iOS positions),
      different RGB shortcut combos (Select+D-pad rather than
      Turbo+Select), pairing names per Gen 1 user manual:
      "Pro Controller" on PC, "CB Stellaris Controller" on
      Android, "Xbox Wireless Controller" on iOS.
    - TRANSPARENT VARIANT -- applies to both gens. Has an extra
      outer RGB ring around the controller body, controlled by
      the same shortcuts as the gen's other RGB zones. Black
      variant does not have this ring. AI is instructed to ask
      about variant when answering RGB-related questions only.
    - COMMON FAILURE MODES TO AVOID (AI-facing notes) telling
      the AI:
        * Don't say Gen 1 has no RGB. Both gens have RGB.
        * Don't say Gen 2 RGB is software-only. Gen 2 RGB has
          gamepad shortcuts AND software.
        * Don't forget the transparent variant's outer ring.
        * Don't confuse the two gens' shortcut combos.
        * Default to Gen 2; switch to Gen 1 only on customer
          signal. Don't proactively ask "Gen 1 or Gen 2?" on
          every query.

  Why default to Gen 2: Gen 1 is discontinued. New sales are all
  Gen 2. The signal-driven Gen-1-fallback approach lets the AI
  serve the common case fluently while still helping legacy
  warranty customers when their questions reveal an older unit.

  ──────────────────────────────────────────────────────────────
  FIX 3 -- SYSTEM_PROMPT: UNIVERSAL FIRMWARE-UPDATE RULE
  ──────────────────────────────────────────────────────────────
  Added a global block to SYSTEM_PROMPT (placed after the Hall
  Effect quick-reference matrix, similar shape -- a cross-product
  factual rule that overrides per-product manual assumptions).

  The rule:
    - For ANY Cosmic Byte product with software support, firmware
      updates are done THROUGH the companion software, NOT through
      a separate firmware-updater tool.
    - The process is always: download companion software from
      thecosmicbyte.com -> connect device in WIRED USB mode ->
      open the software -> use the firmware update option inside
      it.
    - There is NEVER a separate "Firmware Updater" download.
      Never a separate firmware file.
    - EXCEPTION: Stellaris Gen 1 (discontinued) used the
      "Key Linker" mobile app over Bluetooth.
    - Products without software support do not have user firmware
      updates.

  Why the global rule (rather than only Stellaris-specific): the
  same failure mode would have hit Helios, Umbra, Ignis, Phantom
  TKL, Lumora, Aether, and every other software-supported product
  the next time anyone asked about firmware. One global rule is
  cheaper and more robust than per-product KB notes.

  Verification:
     ast.parse on Python 3 confirms file parses (no syntax errors
     introduced by the dict-literal deletion or the SYSTEM_PROMPT
     append). Streamlit components untouched -- this is a pure
     content/data fix, no UI changes.

v2.13.1 (2026-05-07) -- Claude
  - Z-bump: fix StreamlitDuplicateElementKey regression introduced
    in v2.13.0. The admin auth work added three additional
    `stx.CookieManager(key="cb_cookie_mgr")` calls (auth-restore
    check, login success handler, sign-out button) on top of the
    existing one in the v2.12.0 customer history block. I had
    assumed Streamlit dedupes components by key; it does not --
    each call registers a fresh element with the same key, which
    Streamlit refuses with StreamlitDuplicateElementKey.

  Fix:
     Hoist the cookie manager to a single instantiation point
     before the admin gate. Bind the manager and its cookies dict
     to module-level names (_cookie_manager, _cookies) so all
     downstream code -- admin gate, login handler, sign-out
     button inside render_admin(), and the customer history
     block -- reads from the same instance. The original four
     instantiations are reduced to one.

  Specifics:

  1. New top-level block placed just before "# -- ADMIN LOGIN
     GATE --":
        _cookie_manager = None
        _cookies = None
        if not st.session_state.get("embed_mode"):
            _cookie_manager = stx.CookieManager(key="cb_cookie_mgr")
            _cookies = _cookie_manager.get_all()
     Skipped in embed_mode (third-party cookies unreliable in
     iframes; same gating as v2.12.0).

  2. Admin gate auth-restore check no longer creates a manager;
     it reads the shared `_cookies` dict directly. If `_cookies`
     is None (first render, or embed mode) it falls through to
     the login form, same as before.

  3. Login success handler calls `_cookie_manager.set(...)` on
     the shared instance instead of creating its own. Guarded by
     `if _cookie_manager is not None` for the embed_mode edge
     case (admin should never be entered via embed in practice,
     but the guard keeps it from crashing if it ever were).

  4. Sign-out button inside render_admin() also uses the shared
     `_cookie_manager`. Functions can read module-level names, so
     this works without parameter passing. Guarded the same way.

  5. Customer history block updated to use the already-bound
     `_cookies` and `_cookie_manager` instead of instantiating
     its own. The `if not embed_mode` gate stays; it's now only
     guarding the rehydration logic, not the component creation.

  Why this didn't break in v2.12.0 alone: there was only one
  CookieManager instantiation in the file. v2.13.0 added three
  more, and any path that crossed two of them tripped the check.

v2.13.0 (2026-05-07) -- Claude
  - Y-bump: two admin-page UX fixes that user reported:
       (a) Refreshing the admin page logged the operator out
           because admin_authenticated is in st.session_state,
           which Streamlit wipes on hard refresh.
       (b) The admin panel had no way to refresh the data view
           without going Back to Support and re-entering it.

  Fix (a) -- persistent admin auth via signed cookie:

  1. Two new constants near the existing HISTORY constants:
        ADMIN_AUTH_COOKIE_NAME = "cb_admin_auth"
        ADMIN_AUTH_DURATION_HOURS = 8
     Eight hours = roughly one work day. Long enough to avoid
     re-login during a shift; short enough that a forgotten
     browser overnight expires the session.

  2. New helpers _make_admin_auth_token() and
     _verify_admin_auth_token() use HMAC-SHA256 keyed by
     ADMIN_PASSWORD over the expiry timestamp. Token format:
        "<expiry_iso>|<hmac_hex>"
     Stateless: survives Render restart because the password
     comes from environment / secrets, so the same HMAC verifies
     after a redeploy. No server-side token store needed.

  3. Admin gate flow extended:
       - On entering the gate while not authenticated, instantiate
         the cookie manager (same key "cb_cookie_mgr" used by the
         v2.12.0 customer history flow -- Streamlit dedupes the
         component by key) and read cookies.
       - If a cb_admin_auth cookie is present, validate it. On
         success, set admin_authenticated = True and continue to
         render_admin() in the same render. No password prompt.
       - On failed validation or missing cookie, fall through to
         the existing password form.
       - On successful password login, mint a fresh token and call
         cookie_manager.set with expires_at = now + 8h. The cookie
         is what makes the auth survive page refresh.

  4. Brief login-form flash on hard refresh: the cookie manager
     component takes one render to mount (returns None from
     get_all() initially). On hard refresh you may briefly see
     the password field before the second render auto-restores
     the session. Acceptable papercut; a true loading screen
     would add complexity for marginal UX gain.

  Fix (b) -- in-panel actions:

  5. New top-of-panel action row in render_admin() with two
     buttons placed before the existing data divider:
       - "🔄 Refresh data" -- calls st.rerun(). Because
         render_admin() snapshots the log via list(get_log()) at
         the top, a rerun reads the latest store state. No auth
         change.
       - "🚪 Sign out" -- deletes the cb_admin_auth cookie, clears
         admin_authenticated and show_admin in session_state, and
         reruns. This is the explicit "I'm done" action.

  6. Behavior of the existing bottom "<- Back to Support" button
     is unchanged: it sets show_admin = False but keeps the
     auth cookie, so the operator can return to admin without
     re-login. Two distinct actions:
        Back to Support -> go back, stay logged in
        Sign out        -> clear cookie, full logout

  7. New stdlib imports near the top of the file: hmac, hashlib.
     Both are part of the Python standard library; no
     requirements.txt change needed.

  Security notes:
     The token is HMAC'd against ADMIN_PASSWORD, so a stolen
     cookie cannot be forged without the password (or a hash
     match that's astronomically unlikely with SHA-256). However,
     a stolen cookie value is replayable until expiry -- there is
     no per-cookie revocation list. For the threat model of an
     internal admin tool this is fine; if it ever needs hardening,
     options are: shorter expiry, IP binding (with the trade-off
     that it breaks on network change), or a server-side token
     store (loses the stateless-across-restart property).

v2.12.3 (2026-05-07) -- Claude
  - Z-bump: fix Raptor Mouse line in the All-Products compact
    catalogue (line ~4897 before this edit) to match its full
    manual. User confirmed the max DPI is 4800.

  Before:
     - Raptor Mouse: Wired, 3200 DPI. Budget option.
  After:
     - Raptor Mouse: Dual-mode (wired + 2.4GHz, no Bluetooth),
       4800 DPI. Entry-level wireless option.

  Two errors corrected on the same line:
     1. "Wired" -- the Raptor is dual-mode (2.4GHz + wired) per
        its full manual, not wired-only.
     2. "3200 DPI" -- the Raptor's sensor (PixArt 3212) goes from
        800 to 4800 DPI per its full manual; user confirmed.

  Why this matters operationally:
     The compact catalogue is what the AI sees in the system
     prompt when the dropdown is set to "All Products." The full
     per-product manual is only injected when a specific product
     is selected. So a customer in "All Products" mode asking
     "which budget mouse has wireless?" would have been told the
     Raptor is wired (wrong), or one asking "what DPI does the
     Raptor go up to?" would have been told 3200 (wrong by 1600
     DPI). Now both views agree.

  Note: I left the category heading "BASIC / OFFICE" unchanged.
  Strictly speaking, Raptor is now in a slightly different niche
  from Atlas and Umbra (which really are wired-only), but the
  catalogue's coarse buckets still work. Recategorising is a UX
  call, not a correctness fix, and you may want to do it
  alongside any future catalogue restructure.

v2.12.2 (2026-05-07) -- Claude
  - Z-bump: KB content fix to stop the AI claiming the Blitz Tri-Mode
    charging dock is "sold separately" and currently purchasable.
    User reported a real customer interaction where the bot said
    the dock was sold separately, gave a coupon code (ONLINEPAY,
    10% off), and linked to the Blitz Tri-Mode CONTROLLER product
    page when the customer asked where to find the charging dock.
    The dock has not yet launched.

  Root cause:
     The Blitz Tri-Mode manual described the charging dock as
     "sold separately" in three places:
       - Comparison table row: "Charging dock | Yes (sold separately)"
       - Key features list: "Charging dock support (sold separately)"
       - Charging section: "CHARGING: USB-C or Charging Dock (sold
         separately)."
     "Sold separately" reads as a real, currently-purchasable
     accessory. Claude combined that with the controller's product
     URL (the only Blitz product page that exists) and the standard
     ONLINEPAY coupon pattern from elsewhere in the system prompt,
     and produced a confident purchase journey for an item that
     does not yet exist.

  Fix:
     Inserted a "CHARGING DOCK STATUS — IMPORTANT" block right
     under the Blitz vs old-Blitz comparison table. The block:
       (a) States plainly that the dock has NOT YET LAUNCHED and
           will be available on thecosmicbyte.com on its own
           product link when released.
       (b) Explicitly tells the AI not to say "sold separately"
           or "available now," not to link the controller page
           for the dock, and not to apply a coupon code to it.
       (c) Gives the AI the correct response template for when a
           customer asks about the dock: "coming soon, here's how
           to charge in the meantime via USB-C."
     The three legacy "sold separately" mentions are reworded to
     "coming soon (not yet launched)" so the manual is internally
     consistent and the AI can't pattern-match against the old
     phrasing if the override block is partially missed.

  Same failure pattern as v2.12.1 (Raptor software). Both bugs
  are caused by KB sentences that imply a product/feature exists
  when it doesn't. A future content sweep should look for:
     - "sold separately"  (anywhere a product is not yet launched)
     - "Check the website for available X"
     - "X support" without a clear yes/no
     - Mismatches between full manuals and the All-Products
       compact catalogue (still pending: Raptor specs at line
       ~4897 contradict the full manual).

v2.12.1 (2026-05-07) -- Claude
  - Z-bump: KB content fix to stop the AI hallucinating that the
    Raptor Mouse has companion software. User reported a real
    customer interaction where the bot confidently linked
    /downloaddrivers/ for a Raptor and described software features
    (RGB customisation, DPI levels, etc.) that do not exist for
    this model.

  Root cause:
     The Raptor Mouse entry in PRODUCT_MANUALS (line ~2833 before
     this fix) ended its RGB description with:
        "Check thecosmicbyte.com for available Raptor software."
     That phrasing reads as "go check, software is available." The
     AI then pattern-matched against the ~15 other mouse / keyboard
     manuals in the KB that all legitimately point to
     thecosmicbyte.com/downloaddrivers/, and produced a confident
     answer with the URL filled in. The model was being faithful
     to its source material; the source material was the bug.

  Fix:
     Replaced the misleading sentence with an explicit "SOFTWARE:
     NONE" block that:
       (a) states clearly that the Raptor has no companion software
       (b) tells the AI not to direct customers to /downloaddrivers/
           for this model
       (c) gives the AI the correct response to use when a customer
           asks about Raptor software (configured via buttons on
           the mouse itself).
     The surrounding RGB sentence is kept but reworded to make
     hardware-only control explicit.

  Side issue NOT fixed in this bump (flagged for the user):
     The "All Products" compact catalogue at line ~4897 describes
     the Raptor Mouse as "Wired, 3200 DPI. Budget option." which
     contradicts the full manual (dual-mode 2.4GHz + wired, no BT,
     800-4800 DPI). Same product, two different specs in two
     places. Did not touch this in v2.12.1 because the user has
     better visibility on which spec is actually correct. Worth
     reconciling on a future content pass.

v2.12.0 (2026-05-07) -- Claude
  - Y-bump: per-product chat history that persists across browser
    sessions for 7 days. A returning customer on the same browser
    sees their previous conversation rehydrated automatically;
    switching products in the dropdown loads that product's history
    independently. Server-ephemeral storage -- history lives in an
    @st.cache_resource shared store that is wiped on Render restart.
    User explicitly chose this depth in preference to disk/DB
    persistence; if Render redeploys the file (which we do often),
    history is lost. Acceptable tradeoff for a 7-day window.

  Why per-product, not global, history:
     A global thread carries Lumora context into Ares conversations
     etc. The existing API call sends the entire message list plus
     the currently-selected product's manual in the system prompt.
     Mixing products in the message history confuses pronoun
     attribution ("the same on this one"), leaks stale facts (button
     combos differ per controller), and grows token cost linearly.
     Each product gets its own thread; switching products switches
     threads.

  Why server-ephemeral, not persistent:
     Render's filesystem is ephemeral by default. Disk persistence
     would require a paid persistent-disk add-on; a real DB would
     be more setup. User picked the simple option. Worst case: a
     redeploy wipes everyone's history mid-window. Acceptable.

  Implementation:

  1. New dependency: extra-streamlit-components (stx). Provides a
     CookieManager component that exposes browser cookies to
     Python. Add to requirements.txt:
         extra-streamlit-components
     Without this, the import at the top of this file fails and
     the portal will not start.

  2. Constants near the top of the helpers section:
        HISTORY_EXPIRY_DAYS = 7
        HISTORY_COOKIE_NAME = "cb_bid"

  3. New shared store get_history_store() decorated with
     @st.cache_resource. Keys are tuples of (browser_id, product
     name); values are {"messages": [...], "updated_at": datetime}.
     Same lifetime as the existing log store.

  4. Helpers:
        _strip_images_for_history(messages) -> list
            Clones messages, drops base64 image payloads, and
            appends "*[image attached in original message]*" inline
            so the rehydrated conversation flow still reads
            sensibly when the customer scrolls back.
        _load_history(browser_id, product) -> entry or None
            Returns the entry if present and within
            HISTORY_EXPIRY_DAYS; lazily evicts expired entries on
            access.
        _save_history(browser_id, product, messages)
            Persists the conversation. Called only on real state
            transitions (after each AI response, and just before
            the user switches products) -- not on every Streamlit
            rerun.
        _clear_history(browser_id, product=None)
            Drops history for one product or for the whole browser.
        _purge_expired()
            Sweeps expired entries from the store. Cheap; runs
            once per page load.

  5. Cookie + rehydration block placed AFTER the admin
     authentication st.stop() so it does not render on the admin
     page, and BEFORE the customer-facing header. Flow:
        a. Skip entirely if embed_mode is True. Cookies are
           unreliable inside iframes embedded on third-party
           domains (Chrome, Safari, Firefox block third-party
           cookies by default). Embed-mode visits are one-shot
           anyway.
        b. Instantiate CookieManager and call get_all(). On the
           very first render of a new tab, this returns None
           (component still mounting); we skip rehydration on that
           render and pick up on the next rerun. This causes a
           ~100ms delay before history appears -- standard
           behavior for any custom Streamlit component.
        c. If a cb_bid cookie exists, that is the browser ID. If
           not, mint a fresh UUID and call cookie_manager.set with
           expires_at = now + 14 days (2x the history window so a
           returning visitor whose history is alive still has a
           valid cookie).
        d. Look up history for (browser_id, current_product). If
           an entry exists and st.session_state.messages is empty
           (i.e. we're not mid-conversation), rehydrate it and
           stash the entry's updated_at timestamp in
           st.session_state._restored_from for the toast notice.
        e. Use a session_state marker keyed by (browser_id |
           product) to avoid re-rehydrating on every rerun.
        f. Sweep expired entries with _purge_expired().

  6. Toast notice on rehydrate:
        "Restored from your visit on 5 May"
     Shown once per (browser, product) combination per session,
     gated by st.session_state._restored_shown so it does not
     re-fire on every Streamlit rerun.

  7. _on_product_change extended: before switching products, save
     the current product's messages (if non-empty). After
     switching, clear the rehydration marker so the new product
     rehydrates on the next render.

  8. Save-after-response: in the main chat handler, right after
     st.session_state.messages.append({"role": "assistant", ...}),
     call _save_history(bid, product, messages) so each turn
     immediately persists. Skipped in embed mode.

  9. New "Manage history" expander rendered after the chat history,
     visible only when there are messages and not in embed mode.
     Contains a clear-history button and a one-line caption noting
     the 7-day retention. Clear-history wipes both the store and
     the in-session message list and reruns.

  Privacy notes:
     Image attachments are NOT persisted -- they are stripped at
     save time and replaced with the inline placeholder. Warranty
     photos and address-label photos are the most sensitive
     payloads in this portal; they exist only in the live
     conversation and the daily CSV/email digest, never in the
     history store. The customer's IP IS persisted via the v2.10.0
     "Client IP" column in the conversation log; that is unchanged.

v2.11.0 (2026-05-07) -- Claude
  - Y-bump: revert all of v2.9.0 (agent-name tagging). User
    decision: only IP-based identification on the support
    portal; no name capture. Reasoning -- the "Tester ID"
    expander from v2.9.0 was visible to customers (collapsed
    but present), and the value of name tagging was marginal
    once IP logging from v2.10.0 was in place. IP is captured
    without user cooperation, customers see no UI change at
    all, and cross-referencing against the test-portal email
    digest (which has agent name + IP) does not need a name
    on the support side.

  Reverts (relative to v2.10.0):

  1. Removed "Agent Name" column from CSV_COLUMNS. The CSV
     schema goes back to its v2.8.x shape plus the v2.10.0
     "Client IP" column at the end. Existing in-memory rows
     written between v2.9.0 and now have an "Agent Name" key
     that csv.DictWriter will silently drop because of
     extrasaction='ignore' default... actually DictWriter's
     default is 'raise', so we explicitly do NOT carry the
     pre-bump rows forward as-is. Practically: the in-memory
     log resets on each Render restart anyway, so this is
     fine. If you have an older CSV export sitting in email
     with an "Agent Name" column, that file is fine as-is --
     this change only affects new exports going forward.

  2. log_conversation() signature: removed the agent_name=""
     kwarg and the "Agent Name" entry from the row dict.

  3. Call site at the bottom of the chat handler: removed
     the agent_name= argument. client_ip= stays.

  4. Session_state init: removed the block that reads
     `?tester=NAME` from query_params. The param is now
     ignored (Streamlit will not error on unknown params).

  5. Header: removed the _tester_pill rendering. Header
     reverts to just the brand image and the Live badge, as
     it was before v2.9.0.

  6. Removed the entire "Tester ID (internal use)" expander
     that sat under the header. Customers no longer see any
     internal-looking control. This is the main customer-UX
     cleanup the user asked for.

  Net effect:
     The support portal is back to a pure customer-facing
     UI (no internal-only widgets visible) plus the v2.10.0
     IP logging running silently in the background.

v2.10.0 (2026-05-07) -- Claude
  - Y-bump: log the client IP for every conversation row.
    Companion change in app.py captures the test-taker's IP
    once per test session and includes it in the result
    email. Together these enable cross-referencing test
    submissions against support-portal queries by IP --
    stronger than the agent-name tagging from v2.9.0
    because it does not depend on the agent voluntarily
    identifying themselves.

  Implementation:

  1. New helper _get_client_ip() reads X-Forwarded-For from
     st.context.headers (set by Streamlit Cloud and most
     managed proxies). First entry in the comma-separated
     list is the original client. Falls back to X-Real-IP,
     then to "" if neither is present (bare-metal deploys
     without a reverse proxy, or Streamlit < 1.36). Wrapped
     in try/except so any deployment quirk degrades to ""
     rather than crashing the page.

  2. New "Client IP" column appended to CSV_COLUMNS. Placed
     at the end so the visible columns (Date, Time, Session
     ID, Agent Name, Product, Customer Message, AI Response)
     stay in the same order managers are used to seeing in
     the digest. csv.DictWriter fills missing keys with ""
     so older in-memory rows from before the bump still
     write a well-formed CSV.

  3. log_conversation() takes an optional client_ip="" kwarg
     and writes it into the row dict. The single call site
     at the bottom of the chat handler passes
     _get_client_ip() directly so we capture per query --
     this matters because a long-lived browser session can
     change networks (laptop unplugged, switched to mobile
     hotspot) and we want each query attributed correctly.

  Operational notes:
     - Office NAT means multiple agents share one public IP.
       Use IP + timestamp + test-portal email to disambiguate
       which agent was testing at the moment a portal query
       fired from the office IP.
     - Home-network IPs are usually unique per agent, which
       makes attribution clean for remote testing -- record
       each agent's test IP once and look for it in the
       portal log.
     - VPN / mobile carrier CGNAT can defeat IP attribution.
       Combine with v2.9.0 agent-name tagging and the test-
       portal timing flags for a layered signal.

v2.9.0 (2026-05-07) -- Claude
  - Y-bump: tag conversation log rows with the operator's name
    so portal usage during agent-test windows can be cross-
    referenced against test-portal submissions. Companion
    change in app.py records per-question timing -- a join on
    (agent name, timestamp) flags any test answer submitted
    within seconds of a portal query, which is the strongest
    available signal that an agent is Claude'ing the test
    instead of taking it.

  Implementation:

  1. New session_state field "agent_name" populated from a
     `?tester=NAME` query param on page load. Empty string
     for normal customer traffic -- no behavioural change in
     the customer-facing path.

  2. New "Agent Name" column inserted into CSV_COLUMNS
     between "Session ID" and "Product". csv.DictWriter fills
     missing keys with "" by default, so older in-memory rows
     from before the bump still write a well-formed CSV.

  3. log_conversation() takes an optional agent_name=""
     kwarg and writes it into the row dict. The single call
     site at the bottom of the chat handler passes
     st.session_state.get("agent_name", "").

  4. UI: when agent_name is set, a small "Tester: NAME" pill
     renders next to the Live badge in the header so the
     operator visibly knows their queries are being tagged.
     A collapsed "Tester ID" expander below the header lets
     them set/clear the name manually if the URL param was
     missed. Customer traffic without the param sees no
     change at all.

  Operational:
     Distribute per-agent URLs like
     `https://<portal-host>/?tester=Priya` before each test
     window. After the window, build the cross-reference by
     joining test-portal email digests (which now include
     per-question submission timestamps and elapsed seconds)
     against the support-portal CSV log on agent name --
     any portal query within ~60s before a test answer
     submission is the smoking gun.

v2.8.2 (2026-05-07) -- Claude
  - Y-bump: bulk photo export from the admin dashboard.
    Complements the per-thumbnail download from v2.8.1 -- when
    the team needs to grab photos from an entire week's worth
    of warranty/return queries in one go, this is the faster
    path.

  Implementation:

  1. New helper build_images_zip(rows) sits next to
     build_csv_bytes() in the helpers section. Iterates the
     filtered rows, decodes each row's "Image Thumbnails" JSON,
     and writes every photo into an in-memory ZIP file using
     Python's stdlib zipfile module (no new dependency).

  2. Folder structure inside the ZIP:
       {date}_{session_id}/
           01_<original_name_basename>.jpg
           02_<original_name_basename>.jpg
           ...
     Examples:
       07-May-2026_e30e4078/
           01_L3-stick-defect.jpg
           02_packaging-damage.jpg
       06-May-2026_b7724dda/
           01_warranty-card.jpg
     Per-session folders keep all photos from one customer
     interaction together. Folder names include the date so
     they sort chronologically when extracted, and so duplicate
     session-IDs across days never collide. Numeric prefix on
     filenames preserves the order the customer attached them.

  3. Filename sanitisation: original name's basename is used,
     extension forced to .jpg (since stored bytes are JPEG --
     same logic as v2.8.1 single-photo download), and any
     stray path separators are stripped so a malformed name
     can't write outside the intended folder.

  4. Returns (zip_bytes, image_count, conversation_count) or
     (None, 0, 0) if no photos were found across the rows.

  5. UI -- new "📦 Export Photos (ZIP)" section placed right
     below the existing "📧 Email CSV Report" section in the
     admin dashboard. Honors the existing date / product /
     feedback filters at the top -- you filter to what you
     want, then click export.

  6. Button label dynamically shows what's about to be
     exported, e.g. "📦 Download all photos (47 from 23
     conversations · 1.2 MB)" so the admin knows the scope
     and size before clicking.

  7. Empty-state handling:
     - Filters match no rows: yellow warning ("No rows match
       current filters")
     - Filters match rows but none have photos: blue info
       ("No photos in the filtered conversations -- nothing
       to export")
     - ZIP build fails: red error with exception text

  8. Output filename includes the date filter and a timestamp,
     e.g. "cb_photos_07-May-2026_20260507_1430.zip" or
     "cb_photos_all_dates_20260507_1430.zip" -- helps when
     multiple exports accumulate in the admin's downloads.

  Performance note: ZIP is generated in-memory on each render
  while the admin is on the page. With a few hundred filtered
  rows and ~25KB per thumbnail, this is fractions of a second
  -- well within Streamlit's render budget. If filter scope
  ever grows to thousands of rows, can revisit by deferring
  ZIP build until button click via a session_state flag.

v2.8.1 (2026-05-07) -- Claude
  - Z-bump: small UX win on the admin dashboard. Each thumbnail
    in the conversation expander now has a "📥 Download photo"
    button right below it. One click saves a JPEG to the admin's
    computer with the original filename (extension forced to
    .jpg since the bytes are JPEG regardless of what the
    customer originally uploaded — prevents mismatched-MIME
    issues when opening). Removes the need to manually decode
    base64 from the CSV cell when the team wants to forward an
    image to a courier (delivery damage claim) or attach to an
    internal ticket.

  Implementation:
  - Used Streamlit's native st.download_button — no extra
    dependency, no JS hacks. Each button gets a unique key
    f"dl_{row_idx}_{thumb_idx}" so multiple downloads don't
    collide in Streamlit's widget tree.
  - Filename: original name's basename + .jpg. So a customer's
    "L3-defect.png" becomes "L3-defect.jpg" on download
    (matches the actual JPEG bytes).
  - Tiny CSS extension: .stDownloadButton button now picks up
    the same orange CB button styling as .stButton and
    .stFormSubmitButton (was previously rendering as a default
    Streamlit grey button -- looked out of place in the admin
    dashboard).

  No data model changes -- thumbnails were already in the CSV
  from v2.8.0. This bump just adds the download trigger.

  Future bigger improvement still on the table if useful: a
  bulk "📦 Export images for date range" button that ZIPs all
  thumbnails from filtered rows into a single download with
  per-session subfolders. Not done in this bump -- only do
  if/when the per-thumbnail download proves insufficient.

v2.8.0 (2026-05-07) -- Claude
  - Y-bump: NEW FEATURE -- attached photos now visible in the
    Admin dashboard. User confirmed they're on Render Hobby
    (ephemeral filesystem, no persistent disk), so persistent-
    file storage was ruled out -- went with thumbnails inline
    in the CSV log instead. Defaults agreed:
      * Medium thumbnails: 400px wide, JPEG quality 75
      * Retention: natural log lifetime (no extra cleanup needed)
      * Email CSV: thumbnails included automatically
      * Disclaimer: one-line photo-retention disclosure added

  Implementation:

  1. CSV schema -- added new column "Image Thumbnails" to
     CSV_COLUMNS (now 9 columns). Existing rows with no images
     write empty for this column. csv.DictWriter handles
     missing keys gracefully -- backward compatible.

  2. Thumbnail generation -- new helper _make_thumbnails_for_log()
     above log_conversation():
        * Decodes the base64 from each uploaded image
        * Opens via PIL (already imported as _PILImage)
        * Converts to RGB if needed (so RGBA/palette/etc. can
          save as JPEG)
        * Resizes to max 400px wide, preserving aspect ratio,
          using LANCZOS resampling (best quality for downsizing)
        * Saves as JPEG quality=75, optimize=True -- typical
          output is 20-40KB per thumbnail
        * Base64-encodes the JPEG bytes
        * Returns a JSON-serialized list of {name, data} dicts
     Per-image errors are caught individually -- a single bad
     image won't break the whole log entry. If all images fail,
     returns "" so the column stays empty.

  3. log_conversation() -- new optional `images=None` parameter.
     When provided, calls _make_thumbnails_for_log and stores
     the JSON in the new column. Existing call signatures still
     work (images defaults to None).

  4. Call site -- the AI-response handler now passes
     last_user_msg.get("images") into log_conversation. If no
     images attached, this is None and the column stays empty.

  5. Admin dashboard -- the row-expander rendering now reads
     the "Image Thumbnails" column. If non-empty, JSON-decodes
     and renders thumbnails in a 4-column grid (180px wide each)
     between the customer message and the AI response, captioned
     with the original filename. Malformed JSON or old rows
     without the column are handled gracefully.

  6. Email CSV -- no changes needed. build_csv_bytes() uses
     CSV_COLUMNS and writes whatever's in each row dict.
     Thumbnails travel with the email automatically. Each row
     with 4 images is ~80-160KB heftier than text-only rows --
     still very manageable for emailed reports.

  7. Customer disclaimer -- added one line to the existing
     orange-bordered AI disclaimer at the bottom of the chat:
     "Photos you attach are retained briefly with your
      conversation for support quality review."
     Keeps things transparent without scaring customers off
     using the feature.

  Storage math: a typical customer query with 2 images of
  defects/packaging adds ~60KB to one CSV row. Even with 100
  image-attached queries per day, the daily added log size is
  ~6MB, well within Hobby tier's working memory + email-CSV
  practical limits. If volume grows materially, can revisit
  by either:
    (a) reducing thumbnail size further (200px → ~10KB each)
    (b) adding retention cleanup (auto-delete thumbnails from
        log rows older than N days)
    (c) upgrading to Render with persistent disk and switching
        to Option 2 (full images on disk).

v2.7.2 (2026-05-07) -- Claude
  - Z-bump: fix misleading "200MB per file" text on the file
    uploader. User flagged: "200MB per file?" -- the helper text
    Streamlit auto-generates was contradicting the actual 5MB
    limit my Python validation enforces. A customer could pick
    a 50MB photo, wait for it to upload, then get rejected with
    a yellow warning -- bad UX, wasted bandwidth.

  Two parts to the fix:

  1. IN CODE (this bump):
     * Updated the file_uploader label to include the actual
       limits explicitly: "📎 Attach photos of your product or
       issue (optional) -- up to 4 images, 5MB each".
       Customers now see the real constraint before they pick
       a file.
     * Added CSS rules targeting
       [data-testid="stFileUploaderDropzoneInstructions"] small
       and [data-testid="stFileUploader"] section small to
       display:none, hiding Streamlit's default "200MB per file
       • PNG, JPG, WEBP, GIF" text. The accurate limit lives in
       the label + the help tooltip now, not in conflicting
       places.

  2. ON THE SERVER (one-time setup, not a code change in this
     file):
     User should add the env var STREAMLIT_SERVER_MAX_UPLOAD_SIZE=5
     to the Render service. This makes Streamlit enforce the
     5MB limit at the upload stage itself -- the browser refuses
     to even start uploading a file over 5MB. Saves bandwidth
     and gives instant feedback rather than waiting for the
     upload to complete and then being rejected by my Python
     validation.

  No functional changes to image handling, AI processing, or
  message construction. Pure UX accuracy fix on the frontend +
  one infrastructure note for the user.

v2.7.1 (2026-05-07) -- Claude
  - Z-bump: visibility fix for the v2.7.0 image uploader.
    User reported "Where is the add image or file option?" --
    the uploader was rendered correctly but visually invisible:
    label was set to label_visibility="collapsed" and the
    default Streamlit uploader styling blended into the dark
    theme background.

  Two fixes:

  1. Restored the label. Now reads "📎 Attach photos of your
     product or issue (optional)" with a paperclip icon prefix
     so it's obvious what the widget is for. Tooltip on hover
     reads "Up to 4 images, 5MB each. PNG, JPG, WebP, or GIF."

  2. Added explicit CSS targeting [data-testid="stFileUploader"]:
     - Label rendered in the brand orange, 12px, bold.
     - Drop zone given a dashed orange border on a slightly
       lighter dark background (#0c0c0c) so it stands out
       against the page background (#060606). Hover state
       brightens to solid orange border.
     - "Browse files" button styled to match the existing CB
       button language (orange fill, black text, uppercase
       Rajdhani, slight angle, etc.) so it reads as a real
       interactive control rather than greyed-out chrome.
     - Helper text and file size info given the muted-grey
       color used elsewhere in the UI.

  No functional changes -- the uploader, validation, message
  construction, AI image-handling, and logging from v2.7.0 all
  unchanged. Pure visibility fix.

v2.7.0 (2026-05-07) -- Claude
  - Y-bump: NEW FEATURE -- image attachments. Customers can now
    attach up to 4 photos (PNG/JPG/WebP/GIF, 5MB max each) along
    with their message. The AI examines the images and integrates
    what it sees into the response.

  Implementation:

  1. UI -- file uploader added to the chat form (st.file_uploader,
     accept_multiple_files=True, type=[png/jpg/jpeg/webp/gif]).
     Caption above the form tells the customer the limits (up to
     4 photos, 5MB each, supported formats). Uploader sits below
     the text input + Send button inside the same form so files
     submit together with the text on Send / Enter.

  2. Validation -- client-side checks before sending:
     * Cap at 4 images per message (extras dropped, customer
       warned which were skipped).
     * 5MB per file (Anthropic API hard limit; oversized files
       skipped with friendly warning).
     * Media-type detection from upload header, with PIL fallback
       for files where the browser didn't set Content-Type.
     * Files that fail validation are listed back to the customer
       in a yellow st.warning so they know what got dropped --
     no silent failures.

  3. Storage -- session state messages now optionally carry
     "images": [{"data": base64, "media_type": "...", "name": "..."}].
     Backward compatible: messages without "images" key continue
     to work as plain text.

  4. Chat history rendering -- when displaying a user message
     that has attached images, small thumbnails (180px wide) are
     rendered below the message bubble in up to 4 columns, each
     captioned with the original filename. Customers can see what
     they sent in the conversation history.

  5. API call -- the message construction loop was refactored.
     Plain-text user messages still send as a content string
     (existing behaviour, no regression). User messages with
     attached images now send as a content list:
       [
         {"type": "text", "text": "..."},
         {"type": "image", "source": {"type": "base64",
                                      "media_type": "...",
                                      "data": "..."}},
         ...
       ]
     The KB/buy-info injection logic was updated to handle BOTH
     content shapes -- if the first user message is a string, it
     wraps as before; if it's a list of blocks, the wrapper is
     applied to the text block only and image blocks are left
     intact. A note is added to the wrapped text telling the AI
     "the customer attached one or more images with this message
     -- examine each one carefully" so it doesn't ignore them.

  6. System prompt -- new "VISUAL EVIDENCE HANDLING" section
     placed right above the existing PC CONTROLLER TESTING
     section. Covers concrete cases: physical damage (route to
     warranty if defect; explain non-coverage if drop/water/
     tampering); receipts/invoices/warranty cards (read date +
     serial directly); packaging damage on delivery (returns
     portal + ticket, both); keyboard switches (reseat vs
     replacement guidance); LED state photos (mode confirmation);
     Windows error dialog screenshots (read error text verbatim);
     "is this a defect?" close-ups (be honest about manufacturing
     tolerance vs real defect); cable/connector damage (cable
     swap as first step). Plus 6 general rules: reference what
     you see specifically, answer text+image together, ask for
     clearer photos if unclear, be honest about non-coverage,
     never invent image details, never ask for re-upload.

  7. Logging -- the conversation log now records "[+N image(s)
     attached]" appended to the user_question text whenever the
     message included images. Lets analytics/admin dashboard
     see which sessions used the new feature.

  Cost impact -- a typical phone photo costs roughly 1000-2000
  input tokens (depending on dimensions). Per Anthropic's pricing
  for Haiku 4.5 this is single-digit-paise per image. The
  diagnostic accuracy gain (e.g. avoiding wrongly-routed warranty
  tickets, immediate visual confirmation of a defect) is worth a
  lot more than the marginal token cost.

  Out of scope this bump:
  - Video files (Anthropic API doesn't accept video natively;
    would need ffmpeg-based frame extraction -- deferred).
  - Audio (would need separate transcription step -- deferred).
  - Server-side image resizing/compression (5MB limit + 4-image
    cap is enough for v1; can add later if real-world uploads
    hit issues).

  Diagnostic expander from v2.5.2 is still in place -- if any
  image-related API call fails, the technical-details panel will
  show the error and full traceback for fast debugging during
  initial rollout. Plan to remove the expander once image support
  has been validated in production.

v2.6.5 (2026-05-07) -- Claude
  - Z-bump: data correction + new authoritative quick-reference
    matrix for Hall Effect on Ares controllers.

    Production failure on 07 May 2026 (session b7724dda, on the
    Ares product page): customer asked "DOES THIS HAVE BOTH HALL
    EFFECT JOYSTICKS AND TRIGGERS". The AI confirmed Hall Effect
    joysticks but said "Hall Effect triggers — Not documented in
    the manual I have access to" and routed the customer to the
    product page and customer support to confirm. User flagged
    the gap directly: "Yes Ares Tri Mode also has Hall Effect
    Triggers as well as Joystick. Same for Ares Wired, Ares
    Wireless, Ares Pro."

    Root cause: the "Ares" (Tri-Mode) PRODUCT_MANUALS entry was
    the only one of the four Ares variants that didn't mention
    Hall Effect triggers. Pre-fix line read:
      "2026 model: Tri-Mode (...), Hall Effect joystick, 1000Hz
       polling rate."
    -- "joystick" only, "triggers" missing. The other three Ares
    variants (Wired, Wireless, Pro) already correctly stated both
    in their PRODUCT_MANUALS entries -- this was a gap in just one
    of the four entries.

    Fix #1 -- Ares (Tri-Mode) PRODUCT_MANUALS entry updated:
      * "Hall Effect joystick" -> "Hall Effect joysticks AND Hall
        Effect analog triggers" in the generation note.
      * Added a dedicated "HALL EFFECT (2026 BATCH)" section
        mirroring the structure of the Ares Wired and Ares Wireless
        entries -- explicit confirmation that BOTH joysticks AND
        analog triggers are Hall Effect on current models, with the
        older-batch carve-out preserved.

    Fix #2 -- new HALL EFFECT QUICK-REFERENCE MATRIX added to
    SYSTEM_PROMPT (placed right above the LIVE PRICES line, near
    the existing model-disambiguation guidance). The matrix:
      * Confirms BOTH joysticks AND triggers are Hall Effect on
        current-batch Ares (Tri-Mode), Ares Wired, Ares Wireless,
        Ares Pro -- so the AI never has to fall back on "the
        manual doesn't specify".
      * Explicit instruction NOT to hedge: "do not say 'the manual
        doesn't specify' or 'I'm not sure about the triggers' for
        these four controllers."
      * Reference rows for other CB controllers with Hall Effect:
        Quantum (HE joysticks + HE triggers), Stratos Xenon (HE
        joystick + HE triggers), Stellaris 2nd Gen (TMR joysticks
        + HE analog triggers), Blitz Tri-Mode (TMR + HE triggers),
        Drakon (HE joysticks), Lumora (standard, no HE -- be
        honest about this).
      * Safety note: for models NOT in the matrix, ask the customer
        for exact model + batch year before answering -- do NOT
        guess "yes" for models not on the confirmed list.

    The matrix is now always loaded in context, so even if a
    customer asks about Hall Effect on a different product page,
    the AI has the authoritative answer.

v2.6.4 (2026-05-07) -- Claude
  - Z-bump: behavior fix. The Gamepad Tester multi-mode test had
    been added to the system prompt back in v2.5.5 (after the user
    validated it first-hand on real Android hardware), but the AI
    was not proactively offering it when customers reported
    vibration not working on mobile. User flagged this directly:
    "You are not suggesting this option to the customer when they
    claim vibration does not work in mobile."

    Root cause: structural ordering. The "VIBRATION NOT WORKING ON
    ANDROID" section led with per-controller troubleshooting AND
    the warranty-disclaimer line ("this is an Android limitation,
    not covered under warranty"). The Gamepad Tester multi-mode
    test was buried at the end as a "pro tip". The AI was anchoring
    on the first content it saw, dismissing the issue as
    out-of-warranty, and never reaching the actually-helpful
    suggestion at the bottom.

    Fix: hard restructure of the VIBRATION NOT WORKING ON ANDROID
    section.
    1. Added a new ENFORCEMENT RULE at the very top: "your FIRST
       response must offer the multi-mode Gamepad Tester test...
       Do NOT lead with 'this is an Android limitation, not covered
       under warranty' -- that line goes at the END as context,
       after you've offered an actual solution."
    2. The Gamepad Tester multi-mode test now sits FIRST in the
       section as the primary recommendation, with full step-by-step
       instructions and an exact verbatim messaging template the AI
       should use (or come close to). The template starts with
       "I have a suggestion that's been tested first-hand by our
       team and works well..." -- frames it as a positive,
       action-oriented suggestion rather than a deflection.
    3. The warranty/limitation line is now framed as "ONLY AFTER
       you've offered the test above" -- the AI is explicitly told
       to use it as background context, not as the lead.
    4. Per-controller specific notes (Stellaris/Blitz/Drakon
       DualShock shortcut, Lumora R3 method, Ares Tri-Mode PC-only
       carve-out) are kept but moved BELOW the lead recommendation
       and clearly labelled "supplementary -- use as context AFTER
       the test recommendation, not as a substitute for it".
    5. Ares Tri-Mode special case (vibration genuinely doesn't work
       on mobile at all -- PC XInput only) gets explicit guidance:
       "Be upfront with the customer about this rather than running
       them through a test that won't work."
    6. Other supplementary tips (game vibration setting, max
       intensity, OTG, PC verification via hardwaretester.com)
       reframed as "offer these only if the multi-mode test alone
       doesn't help" -- not as the primary path.

    No data changes -- just reordering and stronger enforcement
    language so the AI surfaces the right information first.

v2.6.3 (2026-05-07) -- Claude
  - Z-bump: added 3 customer-self-service URLs that the AI now
    surfaces by trigger phrase. None were previously in the system
    prompt -- the AI had no answer when customers asked
    "where is my order" or "how do I return this".

  New rule #11 in STRICT RULES, with three sub-rules:

  a) ORDER TRACKING -- https://track.thecosmicbyte.com/
     Triggers: "track my order", "where is my order", "when will it
     arrive", "shipment status", "AWB", typo variants (trak / ordr /
     shipement), or any question with an order/tracking number.

  b) RETURNS SUBMISSION -- https://track.thecosmicbyte.com/returns
     Triggers: "I want to return", "how do I return", "send back",
     "exchange this", "wrong product received", "damaged on
     arrival", "DOA", "refund process", typo variants.

  c) SHIPPING & RETURN POLICY -- https://www.thecosmicbyte.com/?page_id=2248
     Triggers: "what is your return policy", "shipping policy",
     "how many days do I have to return", "return window",
     "return charges", "COD available", typo variants.
     Brief summary of key points included (7-day window, original
     packaging required, etc.) but with the explicit instruction to
     link the policy page as the source of truth and NOT make up
     specific clauses. The page is authoritative -- the prompt's
     summary is a quick reference only.

  Routing logic captured at the bottom of the rule:
  - "Where is my order" only -> tracking URL only.
  - Wants to send something back -> returns URL + policy mention.
  - Asks about policy itself -> policy URL + brief summary.
  - Warranty/defect/manufacturing claim -> existing raise-a-ticket
    flow (rule #6/#7), NOT the returns URL. Returns portal is for
    customer-initiated returns within the 7-day window; warranty
    claims are a separate process.
  - The three URLs are SEPARATE -- never substitute one for another.

v2.6.2 (2026-05-07) -- Claude
  - Z-bump: bug fix to AI behavior, no new features. A real customer
    interaction on 07 May 2026 (session e30e4078, on the Ares product
    page) failed badly:

    Customer asked: "Tell me some plastation certified controler"
    The AI responded:
    - Refused with "I can only assist with products available on
      thecosmicbyte.com" -- WRONG, CB sells PlayStation-compatible
      controllers (Quantum and Stratos Xenon).
    - Then explicitly redirected the customer to PlayStation's store
      and "other retailers that carry Sony controllers" -- this
      drives customers AWAY from CB to competitors.
    - Then recommended the Ares (no console support) instead of
      Quantum/Stratos Xenon (the actually-relevant products).

    Why it failed: the existing "NEVER mention competitor brands"
    rule (was rule #1) was too abstract. The AI misclassified
    "PlayStation-certified controller" as "Sony's licensed product
    that CB doesn't carry" rather than "controller that works on
    PlayStation" -- and on the Ares product page, only the Ares
    manual was loaded, so the AI didn't have Quantum/Stratos Xenon
    detail readily in context.

    Fix: inserted a NEW rule #0 at the top of STRICT RULES,
    immediately above the existing competitor rule. It includes:
    (a) Explicit list of trigger phrases ("PlayStation-certified",
        "PlayStation controller", "PS4 controller", "PS5
        controller", "Sony-compatible gamepad") that must surface
        Quantum + Stratos Xenon.
    (b) Charitable typo handling -- common typos to read past:
        plastation/playstaion/ps -> PlayStation, controler ->
        controller, campatible -> compatible.
    (c) Hard prohibition on phrases that send customers off-site
        ("check PlayStation's official store", "visit Sony's
        website", "look at other retailers", etc.).
    (d) Worked example: the EXACT wrong response from session
        e30e4078 quoted verbatim as ❌ WRONG, paired with a ✅
        CORRECT answer that surfaces both Quantum and Stratos
        Xenon with their PS4 (full) and PS5 (PS4 games only) caveats.
    (e) Generalisation note: the same rule applies to Xbox/Switch/
        Logitech/Razer queries -- never redirect to the competitor;
        recommend the closest CB equivalent instead.

    Renumbered the original rule #1 (NEVER mention competitor brands)
    as a continuation -- the new ❌/✅ example is the enforcement
    mechanism, the abstract rule alone wasn't enough.

    Existing data was already correct: Quantum (line 1460) and
    Stratos Xenon (line 1505) both have detailed PRODUCT_MANUALS
    entries flagging "GENUINE CONSOLE SUPPORT", and the
    detect_products keyword map already routes "quantum" /
    "stratos xenon" / "stratos" correctly. The fix is purely
    a routing/framing improvement at the SYSTEM_PROMPT level
    so that even when those PRODUCT_MANUALS aren't injected
    (because the customer didn't name them), the AI still
    knows to surface them for any PlayStation-related query.

v2.6.1 (2026-05-07) -- Claude
  - Z-bump: integrity correction. The v2.6.0 entries for Kailh, Outemu
    Cream variants, and ~24 of 29 Outemu Pre-Lubed switches contained
    fabricated per-variant specs — Claude wrote them from training-data
    inference (with `~` hedge marks in some places) but presented them
    confidently as fact in the manual. User flagged this directly:
    "Tell me have you searched the web for all switch specifications to
    add it? Because website does not have specifications for each color
    and each variation". Honest answer was no — most weren't verified
    from the live web. This bump fixes that.

  WHAT CHANGED:

  1. Source-tag system introduced. Every spec in every brand manual
     is now tagged inline with one of:
       [CB published]                -- spec is on the CB product page
                                        itself or a CB-hosted spec sheet.
       [Web-sourced from {source}]   -- spec is from manufacturer's
                                        official site or reseller datasheet.
       [Specs not publicly documented] -- no verifiable source found.

  2. New SYSTEM_PROMPT block "DISCLOSING WEB-SOURCED SWITCH SPECS"
     placed alongside the existing switch-related content. It tells
     the AI: when citing a [Web-sourced...] spec, ALWAYS disclose
     the source to the customer ("per Cherry's official datasheet
     at cherry.de..." rather than presenting it as a CB spec). For
     [Specs not publicly documented] switches, point the customer to
     CB customer support directly rather than guessing.

  3. Cherry MX -- previously had `45gf, 1.9mm/3.7mm` etc. presented
     without source. Now: every spec line tagged [Web-sourced from
     cherry.de official + multiple datasheets]. Notes that CB-linked
     spec PDFs return 404 and the actual source is Cherry's own
     cherry.de pages and Mouser/Farnell-hosted datasheets. Added
     full datasheet detail (operating force tolerance, IP40 rating,
     bounce time, switching voltage, MX2A generation note, etc.)

  4. Gateron -- per-variant detail dramatically expanded. Web-sourced
     from gateron.com/products/gateron-g-pro-30-switch-set and
     gateron.com/pages/g-pro-20 (the official Gateron compare pages)
     plus mechanicalkeyboards.com, kbdfans, cannonkeys, kprepublic.
     Each of the 5 G Pro variants now has actuation force tolerance,
     bottom-out, pre-travel, total travel, spring length, and lifespan.
     Notes that CB-linked spec PDFs return 404 (same as Cherry).

  5. Kailh -- the worst-affected entry from v2.6.0. Previously had
     "~60g", "~45g" with hedge marks but presented as fact. Now:
     6 variants properly sourced. Added the click-bar detail (Kailh
     blues click on both press AND release, distinctive from
     Cherry/Gateron). Box switches IP56 + 1.8mm/3.6mm. Box Brown V1
     vs V2 difference flagged (V1 mushy 50g tactile, V2 stronger
     75g tactile -- CB doesn't specify which version they stock).
     Silver Speed switch: 40gf actuation, 1.1mm pre-travel, 3.5mm
     total -- 0.1mm shorter than Cherry Speed Silver.

  6. Outemu -- biggest restructure. The 5 CB-published spec sheets
     (Silent Lemon V1, Silent Honey Peach V1, Panda, Yellow Silver,
     Transparent Crystal Linear) kept verbatim and tagged
     [CB published]. Web-sourced specs added for: standard line
     (Black/Blue/Brown/Red), and 12 of the Pre-Lubed series I could
     find sources for (Maple Leaf 55gf, Spring Breeze 40gf tactile,
     Lotus 45gf linear, Maple Cold Plum 60gf linear, Milk Blue 50gf
     clicky, Milk Peach 45gf linear, Milk Tea 45gf tactile, Ocean/
     Silent Ocean ~45gf silent linear, Red Panda tactile, Silent
     Grey 55gf tactile, Silent White 45gf linear, Silent Yellow
     45gf linear). Sources tagged per variant.

  7. Outemu obscure variants explicitly marked [Specs not publicly
     documented]: Jadeite, Jerry, Pink, Tom Silent, White Blue.
     The system prompt routes the AI to direct customers to
     CB customer support for these rather than guessing.

  8. Outemu Cream series (5-Pin pack) — TWO factual corrections to
     v2.6.0:
       - Cream Green Pro: was "tactile" in v2.6.0, actually LINEAR
         per mechkeysshop.com / chosfox official spec.
       - Cream Yellow Pro: was "linear, not pre-lubed" in v2.6.0,
         actually SILENT TACTILE with factory-lube and rubber
         stem dampeners per lumekeebs.com review + multiple
         reseller datasheets. (It's a Boba U4-style nylon switch.)
     Both now properly tagged [Web-sourced from {source}].

  9. CB Optical Switches (H&J) — type classification confirmed
     (Brown=tactile, Red=linear) per H&J Amazon/Newegg listings.
     Detailed actuation force / pre-travel / total travel: not
     published by CB OR by H&J on any verifiable source. Marked
     [Specs not publicly documented] with explicit instruction
     to route customers to CB support for exact specs. Added
     general optical-switch context (IR beam actuation, ~100M
     keystroke typical lifespan, water/dust resistant, no
     debounce delay) sourced from hirosarts.com / varmilo /
     ibuypower educational pages.

  10. Quick Picker section at end of Outemu now uses ONLY verified
      data, no fabricated feel-by-name guesses.

  Sources cross-referenced this session (web fetches):
  - cherry.de (official, Cherry MX Silent Red + Speed Silver)
  - cherryxtrfy.com (Cherry retail spec)
  - mouser.com + farnell.com (Cherry official datasheets)
  - mechanicalkeyboards.com (Cherry + Gateron G Pro 3.0 Yellow)
  - keychron.com (Cherry guide, Kailh guide, G Pro 3.0)
  - deskthority.net wiki (Cherry MX Silent Red + Speed Silver)
  - kailhswitch.com FAQ + guide pages
  - switchandclick.com (Kailh + Outemu deep dives)
  - thekeyboardco.com (Kailh introduction)
  - thegamingsetup.com (Kailh + Outemu guides)
  - mechkeybs.com (Kailh + Outemu)
  - gateron.com official product pages and compare pages
  - gateron.co (Gateron G Pro 2.0 + 3.0 sets)
  - kprepublic.com (Outemu Four Seasons, OTM line, Pro V2)
  - kbdfans.com (Gateron G Pro 3.0 Yellow)
  - cannonkeys.com (Gateron G Pro 2.0 Yellow)
  - mtnkbd.com (Gateron G Pro 2.0/3.0 Yellow)
  - milktooth.com (Outemu switch comparisons)
  - lumekeebs.com (Outemu Cream Yellow Silent Tactile review)
  - mechkeysshop.com / mechkeys.com (Outemu Cream Pro specs)
  - thekapco.com (Outemu Cream Blue spec sheet)
  - chosfox.com (Outemu Cream + Milk + Silent series specs)
  - goblintechkeys.com (Outemu Milk Blue, Milk Peach)
  - thoccexchange.com (Outemu Maple Leaf)
  - ymdkey.com (Outemu Four Seasons spec)
  - hirosarts.com (Outemu guide, optical switch info)
  - varmilo, ibuypower (general optical switch info)
  - newegg.com / Amazon (H&J Optical listings, type confirm)

  All four CB-linked spec-sheet PDFs (Cherry Silent Red, Cherry
  Speed Silver, Gateron G Pro 2.0 Yellow, Gateron G Pro 2.0 Silver)
  return 404 as of last check -- fact noted in each entry.

v2.6.0 (2026-05-06) -- Claude
  - Y-bump: added 5 switch products under the Option B workflow.
    User sent 5 product URLs covering the entire Keyboard Mechanical
    Switches category. Each page was fetched live; data below is from
    the actual product pages (not search snippets, not training data).

  NEW ENTRIES:
  - Cherry MX added to THIRD_PARTY_BRAND_MANUALS (between Outemu and Moza).
    SKU CHERRYMX, 5-Pin, Pack of 10, ₹449. Only 2 variants on CB:
    MX Silent Red and MX Speed Silver (both linear). Per-variant
    spec-sheet references included. Now auto-routes via the v2.5.7
    wiring -- Cherry MX queries skip web search and use this manual.
    This was the last brand in the THIRD_PARTY_BRANDS keyword list
    that fell back to web search; only Brook, Fanatec, Thrustmaster
    remain on web-search fallback now.
  - Cosmic Byte Optical Switches added as a CB product (NOT a third-
    party brand — manufactured by H&J for CB, fits only the Trinity
    Optical keyboard). Added entry to PRODUCT_URLS and a dedicated
    section in SYSTEM_PROMPT placed near the existing switch-related
    content. SKU OPTICALSWITCHES, Pack of 20, ₹145. Only 2 variants:
    Brown and Red. CRITICAL routing rule captured in the section:
    these are NOT compatible with any other CB keyboard -- they use
    a different (light-based) actuation mechanism and only fit the
    Trinity socket. Customers with non-Trinity keyboards must be
    redirected to mechanical switches (Outemu/Gateron/Kailh/Cherry MX).

  CORRECTIONS TO EXISTING ENTRIES (live page data overrode prior info):
  - Gateron: replaced entry with authoritative variant list. The OLD
    entry claimed "3-pin and 5-pin variants available" and listed
    "Milky Yellow" and "Brown" as variants -- NEITHER is on the
    actual product page. Correct: 5-Pin only, 7 actual variants
    (Blue, Red, G Pro 3.0 Blue/Red/Yellow Pre-Lubed, G Pro 2.0
    Yellow/Silver Pre-Lubed). Spec sheets exist for G Pro 2.0
    Yellow and Silver only. 50M keystroke rating retained.
  - Kailh: replaced entry. Old entry mentioned generic "Speed
    switches"; the actual page lists "Silver Switch" specifically
    (Kailh's Speed line). Old entry also missing Box Brown.
    Correct: 6 actual variants -- Blue, Brown, Red, Box Brown,
    Box Red, Silver. Box variants are typically 5-pin (CB lists
    them all under one SKU but the box housing may indicate 5-pin).
  - Outemu: kept the rich 3-Pin Pack of 20 detail (29 variants,
    5 detailed spec sheets). Filled in the previously-empty 5-Pin
    Pack of 20 section with its actual 4 Cream variants (Cream
    Blue/Green/Pink Pre-Lubed + Cream Yellow). Added a critical
    note that the 3-Pin and 5-Pin Outemu packs have COMPLETELY
    different switch lineups -- previously the entry implied they
    were the same product in different pin counts, which is wrong.

  Source URLs (each fetched live from thecosmicbyte.com):
  - https://www.thecosmicbyte.com/product/cherry-mx-mechancial-5-pin-switches-compatible-with-hot-swappable-keyboards-pack-of-10/
  - https://www.thecosmicbyte.com/product/cosmic-byte-optical-switches-pack-of-20/
  - https://www.thecosmicbyte.com/product/gateron-mechanical-switches-compatible-with-cosmic-byte-hot-swappable-keyboards-qty-1pc/
  - https://www.thecosmicbyte.com/product/kailh-mechanical-switches-for-swappable-keyboards-pack-of-10/
  - https://www.thecosmicbyte.com/product/outemu-mechanical-switches-for-hot-swappable-keyboards-5-pin-pack-of-20/

v2.5.7 (2026-05-06) -- Claude
  - User chose Option A: wire THIRD_PARTY_BRAND_MANUALS into the system
    prompt at runtime so the structured manuals we collect actually get
    used. Previously the dict was defined but unused.
  - Renamed three dict keys for direct lookup against detect_third_party_brand
    output: "Gateron Switches" -> "Gateron", "Kailh Switches" -> "Kailh",
    "Outemu Switches" -> "Outemu". "Moza" and "Cammus" already matched.
    Lookup is now a single dict.get() call, no mapping layer needed.
  - Modified the API call site in the AI-response block. New behavior:
      * detect_third_party_brand returns brand name (unchanged).
      * If THIRD_PARTY_BRAND_MANUALS has a manual for that brand:
          - Inject the manual directly into the system prompt under a
            "=== THIRD-PARTY BRAND MANUAL: {brand} ===" header.
          - Tell the AI it's authoritative for what CB sells.
          - DO NOT enable web search (faster + cheaper response, manual
            covers everything we know about the brand on CB).
          - For off-catalog questions, AI is told to direct customers
            to the brand site URL or CB product page.
      * If no manual exists (Cherry MX, Brook, Fanatec, Thrustmaster):
          - Keep current behavior: enable web search + brand addendum.
    This means Outemu/Gateron/Kailh/Moza/Cammus queries no longer trigger
    a web search call -- they get answered from the structured manuals.
  - Updated the docstring "Key dicts" map to reflect that
    THIRD_PARTY_BRAND_MANUALS is now consumed at runtime.

v2.5.6 (2026-05-06) -- Claude
  - First product variant addition under the user's "Option B" workflow
    (one product per turn, scraped from the live thecosmicbyte.com page).
  - Added new entry "Outemu Switches" to THIRD_PARTY_BRAND_MANUALS,
    placed between Kailh and Moza so all switch-brand entries stay
    grouped before the sim racing brands. Captures:
      * 3 SKUs sold on CB: 3-Pin Pack of 20, 5-Pin Pack of 20, and
        Certified Refurbished Pack of 20 (with all 3 product URLs).
      * Compatibility rules: 3-pin fits all CB hot-swap keyboards;
        5-pin fits Astra/Phantom TKL/Phantom TKL Wired only.
      * Full list of all 29 switch-type variants as published on the
        Pack of 20 (3-Pin) product page: 4 standard (Blue/Brown/Red/
        Black) plus 25 Pre-Lubed (incl. silent variants, fruit/tea
        themed names, Yellow Silver, Transparent Crystal, etc).
      * Detailed published spec sheets for the 5 switches CB publishes
        data for: Silent Lemon V1, Silent Honey Peach V1, Panda,
        Yellow Silver, Transparent Crystal Linear (operating force,
        bottom-out, travel distances, materials, lube status).
      * Price range (₹145–₹325 for new 3-Pin, ₹75–₹140 for refurbished).
      * No-warranty / no-return policy reiterated.
      * "Quick picker" section grouping switches by use-case so the AI
        can recommend appropriately based on what the customer wants
        (quiet typing / gaming linear / tactile bump / clicky / RGB).
  - Source URL: https://www.thecosmicbyte.com/product/outemu-mechanical-switches-for-swappable-keyboards-pack-of-20/
  - Note: THIRD_PARTY_BRAND_MANUALS is still not consumed at runtime --
    third-party brand queries continue to use web search via
    detect_third_party_brand(). This entry is reserved for a future
    merge into the system prompt OR direct lookup; either way, the
    structured knowledge is now in the file.

v2.5.5 (2026-05-06) -- Claude
  - User confirmed v2.5.4 fixes resolved the "Unable to connect" error.
    Portal is now responding to queries.
  - User shared first-hand validation that the Android Bluetooth-mode
    gamepad-tester approach actually works on real hardware. Reinforced
    the existing PRO TIP section in the system prompt:
      * Added "✅ VALIDATED BY THE COSMIC BYTE TEAM" line at the top of
        the section so the AI can recommend the approach confidently
        rather than tentatively.
      * Updated the customer-facing messaging template to use the user's
        own empathetic phrasing -- "customers might need to try different
        things to find what works for their specific phone — that's
        normal, not a fault." This shifts tone from purely technical
        ("compatibility variation, not hardware fault") to acknowledging
        the customer's effort.
  - Diagnostic expander from v2.5.2/v2.5.3 is INTENTIONALLY KEPT for now
    as a safety net. Will be removed in a future patch once the user has
    run several successful queries and confirms nothing else is broken.

v2.5.4 (2026-05-06) -- Claude
  - ROOT CAUSE FOUND. The "Unable to connect" error has been failing for
    every query because of two pre-existing variable-name bugs in the
    AI-response code block (lines 3710 + 3714 of the previous version).
    Neither was introduced by recent edits -- both have been in the file
    from the original version, on the main API-call code path.
      Bug 1: line 3710 referenced `user_input`, which is only defined in
        the form block FURTHER DOWN in the file (line 3768). Streamlit
        runs the script top-to-bottom on every interaction, so when the
        AI-response block executes, the form below it hasn't run yet --
        `user_input` doesn't exist in scope. Fix: use `user_question`,
        which IS defined just above the block at line 3655.
      Bug 2: line 3714 referenced `kb_content`, which is never defined
        anywhere in the file. The correct variable from the surrounding
        code is `knowledge` (defined at lines 3665/3671/3673/3675).
        This bug would have triggered immediately after fixing Bug 1.
    Both fixed in this version. The portal should now respond to queries
    once v2.5.4 is deployed and the footer reads v2.5.4.
  - Diagnostic expander from v2.5.2/v2.5.3 is intentionally KEPT for now,
    so if anything else fails post-deploy, we still see the traceback.
    A future v2.5.5 patch can remove it once we confirm the portal works
    cleanly across multiple test queries.

v2.5.3 (2026-05-06) -- Claude
  - Deployment-verification patch. After v2.5.2 added a diagnostic expander,
    user reported the same "Unable to connect" error twice with no expander
    visible in the screenshots -- strongly suggesting the deployed code was
    still an older version. To make this impossible to misdiagnose:
      * Added "v2.5.3" label to the bottom-right of the page footer using
        the __version__ constant. Now the user can see at a glance which
        version is actually live.
      * Set the diagnostic expander to expanded=True so the error details
        appear automatically when the API call fails -- no clicking needed.
      * Added a startup print of the version to server logs (visible in
        Streamlit Cloud / deployment logs) so deploys can be confirmed
        without opening the UI.
    Once deployed, the footer should read "v2.5.3" and the next failed
    request will show the full traceback inline. That traceback is what
    we need to identify the root cause of the "Unable to connect" error.

v2.5.2 (2026-05-06) -- Claude
  - DIAGNOSTIC PATCH. The deployed app showed "Unable to connect" with no
    detail when the customer asked about Blitz vibration on Android. The
    exception handler at the API-call site was swallowing the real error.
    Modified it to:
      * Keep the existing friendly st.error for customers.
      * Add a collapsible "Technical details" expander showing error type,
        message, HTTP status (if available), response body (if available),
        and full Python traceback.
      * Print the same to server logs via print(..., flush=True) so it
        appears in Streamlit Cloud / deployment logs.
    Once the root cause is identified and fixed, this expander block can
    be removed in a future patch (it's marked with a comment).

v2.5.1 (2026-05-06) -- Claude
  - Replaced the soft "when you share this file" paragraph in the docstring
    with a hard ASSISTANT EDIT PROTOCOL block: pre-edit checklist, post-edit
    checklist, format notes, and an explicit warning not to type literal
    triple-quote sequences inside this docstring (which would close it).
    Goal: reduce the risk that future Claude instances forget to log
    changes when editing the file.
  - No code changes -- documentation/protocol only.

v2.5.0 (2026-05-06) -- Claude
  - Added "PC CONTROLLER TESTING" section to the system prompt, recommending
    https://hardwaretester.com/gamepad as the first-line diagnostic for PC
    vibration / input issues. Framed as a warranty-deflection step: if the
    controller works there, the issue is game-side, not hardware.
    Inserted just before the "ANDROID VIBRATION & DUALSHOCK MODE GUIDE"
    section so the AI sees it as the PC counterpart to the Android test.
    Includes a Hindi/Hinglish messaging template.
  - Fixed 5 pre-existing parse errors that were preventing the file from
    running at all (Python ast.parse failed before the app could load):
      * "Ignis Mouse" URL in PRODUCT_URLS was split mid-string by an
        accidentally-pasted keyboard-manual line. Rejoined.
      * Closing triple-quote of "Ares Wireless" entry and opening of the
        next dict key for "Blitz Tri-Mode" had been merged into a single
        bullet line. Restored as a proper dict-entry boundary.
      * Orphan duplicate CHARGING/WARRANTY fragment (with leading
        "Charging Dock" chopped to "g Dock") after Blitz Tri-Mode entry.
        Removed.
      * Third-party brand manuals (Gateron / Kailh / Moza / Cammus) were
        sitting outside any dict, indented as if inside detect_product()
        but after its `return` statement, plus a duplicate copy of
        Moza+Cammus right after. Wrapped the legitimate copy in a proper
        module-level dict named THIRD_PARTY_BRAND_MANUALS; deleted the
        duplicate.
      * Orphan "BLUETOOTH POLLING RATE: ..." paragraph at module scope
        after all the Streamlit code. Removed.
  - Named the recovered third-party-brand manuals dict
    THIRD_PARTY_BRAND_MANUALS (NOT THIRD_PARTY_BRANDS) to avoid silently
    overwriting the existing keyword-lookup dict that powers
    detect_third_party_brand() and the web-search trigger.

v2.4.x (prior to 2026-05-06, undated) -- User
  - Added "PRO TIP -- GAMEPAD MODE COMPATIBILITY TEST" section inside the
    "ANDROID VIBRATION & DUALSHOCK MODE GUIDE". Tells customers to use
    gamepad-tester.com in a mobile browser to find which Bluetooth mode
    (DInput / DualShock / iOS) makes vibration work on their specific
    phone, and to use that mode for gaming. Framed as compatibility
    variation, not warranty.

v2.x (earlier, undated) -- User
  - Original support portal: Streamlit UI, Claude Haiku 4.5 integration,
    PRODUCT_MANUALS for the full Cosmic Byte catalog (controllers, mice,
    keyboards, headsets, accessories, cables, sim racing), product
    detection from page title, web search for third-party brands
    (Gateron, Kailh, Outemu, Cherry MX, Moza, Cammus, Brook, Fanatec,
    Thrustmaster), feedback logging via Google Sheets, email transcripts,
    admin dashboard.

==============================================================================
"""

__version__ = "2.41.1"

import streamlit as st


# v2.28.1: helper to suppress per-rerun log spam.
#
# Streamlit re-executes the entire script top-to-bottom on every user
# interaction (button click, dropdown change, message send, etc.). That
# means any plain `print()` at module scope fires on every rerun — under
# modest concurrent load (~30 user actions per 75s) this floods the
# Render log stream with duplicate startup banners and makes real events
# (OOM restarts, errors) hard to spot.
#
# Routing those prints through this helper makes them fire ONCE per
# worker process for each unique message string. `@st.cache_resource`
# caches the return value across reruns AND across sessions; the first
# call with a given `msg` runs the body (which prints), subsequent calls
# with the same `msg` return the cached True without re-running.
#
# Use for startup banners and one-time config-state messages only.
# Do NOT use for per-request logging where you want every event recorded.
@st.cache_resource(show_spinner=False)
def _log_once_per_process(msg: str) -> bool:
    print(msg, flush=True)
    return True


import anthropic
import os
import hmac
import hashlib
import threading
import extra_streamlit_components as stx
from datetime import datetime, timedelta, timezone

# Print version on startup so it appears in deployment logs (Streamlit Cloud, etc.)
# Helps confirm which version is actually live after a deploy.
# v2.28.1: routed through _log_once_per_process (was bare print, fired
# on every script rerun).
_log_once_per_process(f"[support_portal_v2] starting up — app version {__version__}")

# ── PRODUCT BUY LINKS ──
import uuid
import json
import csv
import re             # v2.26.0: risk-flagging regex patterns in admin
import secrets        # v2.32.0: cryptographically-secure admin OTP generation
import base64
import io
import zipfile
import smtplib
import time          # v2.24.0: cache TTL on bot API fetch
import requests      # v2.24.0: bot API fetch (already a transitive dep)
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# ============================================================================
# Knowledge base (shared with discord_bot.py via cb_kb.py).
# All product data, system prompt, catalogues, third-party brand info, and
# product-detection helpers were extracted into cb_kb.py in v2.22.0 so the
# Discord bot can import them without pulling in Streamlit. See cb_kb.py
# header for the full move list and standing edit protocol.
# ============================================================================
from cb_kb import (
    PRODUCT_URLS,
    KNOWLEDGE_BASE,
    PRODUCTS,
    SYSTEM_PROMPT,
    match_product_from_title,
    THIRD_PARTY_BRAND_MANUALS,
    CATALOGUE_CONTROLLERS,
    CATALOGUE_MICE,
    CATALOGUE_KEYBOARDS,
    CATALOGUE_HEADSETS,
    CATALOGUE_ACCESSORIES,
    CATALOGUE_ALL,
    THIRD_PARTY_BRANDS,
    THIRD_PARTY_BRAND_URLS,
    detect_third_party_brand,
    detect_products_from_message,
    detect_product_from_message,
)

# Decode CB logo for use as favicon
import io as _io, base64 as _b64
from PIL import Image as _PILImage
_favicon_bytes = _b64.b64decode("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")
_favicon_img = _PILImage.open(_io.BytesIO(_favicon_bytes))
st.set_page_config(page_title="Cosmic Byte Support", page_icon=_favicon_img, layout="centered")

CB_LOGO = "data:image/png;base64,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"



st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=Sora:wght@400;500;600&family=JetBrains+Mono:wght@400;500;700&display=swap');
:root{
  /* v2.41.0: Cosmic Byte Brand Guidelines v1.0 tokens (identical to warranty.thecosmicbyte.com) */
  --cb-bg:#0a0f15;--cb-bg-soft:#0c131b;--cb-surface:#101820;--cb-surface-2:#17212c;
  --cb-line:rgba(184,190,196,.14);--cb-line-soft:rgba(184,190,196,.10);
  --cb-ink:#F4F6F8;--cb-ink-2:#B8BEC4;--cb-ink-3:#8b939b;
  --cb-accent:#FF9E1B;--cb-accent-2:#F4F6F8;--cb-accent-soft:rgba(255,158,27,0.10);
  --on-accent:#101820;
  /* legacy aliases — any leftover var() reference resolves to the brand palette */
  --orange:#FF9E1B;--orange-dim:rgba(255,158,27,0.10);--orange-border:rgba(184,190,196,.14);
  --bg:#0a0f15;--s1:#101820;--s2:#17212c;--border2:rgba(184,190,196,.14);--text:#F4F6F8;--muted:#8b939b;
}
html,body,[class*="css"],[data-testid="stAppViewContainer"],[data-testid="stApp"],.stApp{
  background-color:var(--cb-bg)!important;color:var(--cb-ink);
  font-family:'Sora',-apple-system,BlinkMacSystemFont,sans-serif;
  padding-top:0!important;margin-top:0!important;}
h1,h2,h3,h4,h5,h6{font-family:'Bricolage Grotesque',sans-serif!important;font-weight:800!important;color:var(--cb-ink)!important;letter-spacing:-0.02em!important;}
.main .block-container{max-width:780px;padding-top:0!important;padding-bottom:4rem;margin-top:0!important;position:relative;z-index:1;}
[data-testid="stHeader"]{display:none!important;height:0!important;min-height:0!important;visibility:hidden!important;}
section[data-testid="stMain"] > div:first-child{padding-top:0!important;}
div[data-testid="stVerticalBlock"] > div:first-child{padding-top:0!important;}
.appview-container .main .block-container{padding-top:0!important;}
/* v2.40.1: current Streamlit renders the main container as stMainBlockContainer (not .main) -- the
   zero-padding rules above never matched, leaving the 96px default top padding. Also collapse the
   zero-height style-injection blocks and the fixed-position glow holder so they stop consuming the
   16px flex gap each (4 x 16px). Measured: header moved from y=160 to y=12 with glow intact. */
div[data-testid="stMainBlockContainer"],.stMainBlockContainer{padding-top:3.1rem!important;}
#cb-strip{position:fixed;top:0;left:0;right:0;z-index:999;height:36px;line-height:36px;text-align:center;background:var(--cb-surface-2);border-bottom:1px solid var(--cb-line);font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:500;letter-spacing:0.12em;text-transform:uppercase;color:var(--cb-accent);}
div[data-testid="stElementContainer"]:has(> .stMarkdown [data-testid="stMarkdownContainer"] > style:only-child){display:none!important;}
div[data-testid="stElementContainer"]:has(#cb-glow-bl){position:absolute!important;height:0!important;margin:0!important;padding:0!important;}
[data-testid="stSidebar"]{background:var(--cb-bg-soft)!important;}

.cb-header{display:flex;align-items:center;justify-content:space-between;padding:0.5rem 0 0.7rem;border-bottom:1px solid var(--cb-line);margin-bottom:0.8rem;position:relative;}
.cb-header::after{content:'';position:absolute;bottom:-1px;left:0;width:64px;height:3px;background:var(--cb-accent);border-radius:100px;}
.cb-brand{display:flex;align-items:center;gap:14px;}
.cb-logo-text{display:none;}
.cb-tagline{display:none;}
.cb-live-badge{background:var(--cb-accent);color:var(--on-accent);font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;padding:6px 16px;border-radius:100px;}
.status-dot{width:7px;height:7px;background:#22C55E;border-radius:50%;display:inline-block;margin-right:6px;box-shadow:0 0 8px rgba(34,197,94,0.7);animation:blink 2s infinite;}
@keyframes blink{0%,100%{opacity:1;}50%{opacity:0.4;}}

.cb-label{font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:700;letter-spacing:0.16em;text-transform:uppercase;color:var(--cb-accent);margin-bottom:6px;display:flex;align-items:center;gap:10px;}
.cb-label::after{content:'';flex:1;height:1px;background:linear-gradient(to right,var(--cb-line),transparent);}

.msg-user{display:flex;justify-content:flex-end;margin:10px 0;}
.msg-user-bubble{background:var(--cb-surface-2);color:var(--cb-ink);font-weight:500;padding:11px 18px;border-radius:18px 18px 4px 18px;max-width:78%;font-size:14px;line-height:1.55;font-family:'Sora',sans-serif;border:1px solid rgba(255,158,27,.55);border-right:3px solid var(--cb-accent);}
.msg-bot{display:flex;gap:10px;align-items:flex-start;margin:10px 0;}
.msg-bot-icon{width:34px;height:34px;flex-shrink:0;background:var(--cb-accent-soft);border:1px solid var(--cb-line);border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:16px;margin-top:2px;}
.msg-bot-bubble{background:var(--cb-surface);border:1px solid var(--cb-line);border-left:3px solid var(--cb-accent);color:var(--cb-ink-2);padding:13px 17px;border-radius:4px 14px 14px 14px;max-width:85%;font-size:14px;line-height:1.72;font-family:'Sora',sans-serif;box-shadow:0 2px 10px rgba(0,0,0,0.25);}
.msg-bot-bubble strong{color:var(--cb-ink)!important;}
.msg-bot-name{font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:700;letter-spacing:0.12em;text-transform:uppercase;color:var(--cb-accent);margin-bottom:7px;}

.stTextInput input{background:var(--cb-surface)!important;border:1px solid var(--cb-line)!important;border-radius:8px!important;color:var(--cb-ink)!important;font-size:14px!important;padding:12px 16px!important;font-family:'Sora',sans-serif!important;}
.stTextInput input:focus{border-color:var(--cb-accent)!important;box-shadow:0 0 0 3px rgba(255,158,27,0.18)!important;}
.stTextInput input::placeholder{color:var(--cb-ink-3)!important;}
.stSelectbox > div > div{background:var(--cb-surface)!important;border:1px solid var(--cb-line)!important;border-radius:8px!important;color:var(--cb-ink)!important;}
.stSelectbox > div > div:focus-within{border-color:var(--cb-accent)!important;box-shadow:0 0 0 3px rgba(255,158,27,0.18)!important;}
.stSelectbox svg{fill:var(--cb-accent)!important;}

.stButton button,.stFormSubmitButton button,.stDownloadButton button{background:var(--cb-accent)!important;color:var(--on-accent)!important;border:1px solid var(--cb-accent)!important;border-radius:100px!important;font-weight:700!important;font-size:11px!important;letter-spacing:0.1em!important;text-transform:uppercase!important;font-family:'JetBrains Mono',monospace!important;padding:11px 22px!important;clip-path:none!important;box-shadow:none!important;transition:all 0.2s!important;}
.stButton button:hover,.stFormSubmitButton button:hover,.stDownloadButton button:hover{background:var(--cb-accent-2)!important;color:var(--on-accent)!important;border-color:var(--cb-accent-2)!important;transform:translateY(-2px)!important;box-shadow:0 6px 22px rgba(255,158,27,0.4)!important;}
[data-testid="stForm"]{border:none!important;padding:0!important;}
/* v2.41.0 button system (Brand Guidelines 07): primary = orange bg / #101820 text, hover = white bg;
   secondary = orange outline; ghost = grey outline. All Sora 600, UPPERCASE, +0.04em, pill. */
button[data-testid^="stBaseButton"]{font-family:'Sora',sans-serif!important;font-weight:600!important;font-size:13px!important;letter-spacing:0.04em!important;text-transform:uppercase!important;border-radius:100px!important;padding:10px 20px!important;box-shadow:none!important;transition:background .15s,color .15s,border-color .15s!important;}
button[data-testid="stBaseButton-secondaryFormSubmit"],button[data-testid="stBaseButton-primary"],button[data-testid="stBaseButton-secondary"]{background:var(--cb-accent)!important;color:#101820!important;border:1.5px solid var(--cb-accent)!important;}
button[data-testid="stBaseButton-secondaryFormSubmit"]:hover,button[data-testid="stBaseButton-primary"]:hover,button[data-testid="stBaseButton-secondary"]:hover{background:#F4F6F8!important;color:#101820!important;border-color:#F4F6F8!important;}
div[class*="st-key-qq_"] button,div[class*="st-key-show_earlier_history"] button{background:transparent!important;color:var(--cb-ink-2)!important;border:1.5px solid rgba(184,190,196,.14)!important;text-transform:none!important;letter-spacing:0!important;font-weight:500!important;}
div[class*="st-key-qq_"] button:hover,div[class*="st-key-show_earlier_history"] button:hover{color:var(--cb-ink)!important;border-color:rgba(184,190,196,.32)!important;background:var(--cb-surface-2)!important;}
[data-testid="stFileUploader"] button,[data-testid="stFileUploader"] button[data-testid="stBaseButton-secondary"]{background:transparent!important;color:#F4F6F8!important;border:1.5px solid var(--cb-accent)!important;font-family:'Sora',sans-serif!important;font-weight:600!important;text-transform:uppercase!important;letter-spacing:0.04em!important;border-radius:100px!important;}
[data-testid="stFileUploader"] button:hover,[data-testid="stFileUploader"] button[data-testid="stBaseButton-secondary"]:hover{background:var(--cb-accent-soft)!important;color:#F4F6F8!important;border-color:var(--cb-accent)!important;}
button[data-testid^="stBaseButton"]:focus-visible{outline:2px solid var(--cb-accent)!important;outline-offset:2px!important;}

/* File uploader — dark dashed dropzone */
[data-testid="stFileUploader"] label{color:var(--cb-accent)!important;font-size:12px!important;font-weight:600!important;font-family:'Sora',sans-serif!important;margin-bottom:6px!important;}
[data-testid="stFileUploader"] section{background:var(--cb-bg-soft)!important;border:1px dashed var(--cb-line)!important;border-radius:10px!important;padding:8px 12px!important;}
[data-testid="stFileUploader"] section:hover{border-color:var(--cb-accent)!important;background:var(--cb-accent-soft)!important;}
[data-testid="stFileUploader"] section button{background:var(--cb-accent)!important;color:var(--on-accent)!important;border:none!important;border-radius:100px!important;font-weight:700!important;font-size:11px!important;letter-spacing:0.08em!important;text-transform:uppercase!important;padding:6px 14px!important;clip-path:none!important;font-family:'JetBrains Mono',monospace!important;}
/* Hide Streamlit's default "200MB per file" helper text — it's wrong (we enforce 5MB). */
[data-testid="stFileUploaderDropzoneInstructions"] small,[data-testid="stFileUploader"] section small{display:none!important;}
[data-testid="stFileUploader"] section > div:first-child{color:var(--cb-ink-3)!important;font-size:12px!important;}

/* v2.41.0: the legacy kind="secondary" / stHorizontalBlock rule (dark bg + orange text, 16px) is gone -- it overrode every
   button incl. Send. Button variants now live in the "v2.41.0 button system" block above. */

hr{border-color:var(--cb-line)!important;}
.cb-footer{margin-top:1.2rem;background:var(--cb-surface);border:1px solid var(--cb-line);border-radius:12px;padding:18px 20px 16px;font-family:'JetBrains Mono',monospace;color:var(--cb-ink-3);}
.cb-footer-row{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;}
.cb-footer-help{font-family:'Sora',sans-serif;font-size:13px;color:var(--cb-ink-2);}
.cb-footer-help strong{color:var(--cb-ink);font-weight:600;}
.cb-footer-actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center;}
.cb-btn{display:inline-flex;align-items:center;gap:6px;font-family:'Sora',sans-serif;font-weight:600;font-size:12px;letter-spacing:0.04em;text-transform:uppercase;padding:9px 16px;border-radius:100px;text-decoration:none!important;transition:background .15s,color .15s,border-color .15s;}
.cb-btn-primary{background:var(--cb-accent);color:#101820!important;border:1.5px solid var(--cb-accent);}
.cb-btn-primary:hover{background:#F4F6F8;border-color:#F4F6F8;color:#101820!important;}
.cb-btn-ghost{background:transparent;color:var(--cb-ink-2)!important;border:1.5px solid rgba(184,190,196,.14);}
.cb-btn-ghost:hover{color:var(--cb-ink)!important;border-color:rgba(184,190,196,.32);}
.cb-footer-meta{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-top:14px;padding-top:12px;border-top:1px solid var(--cb-line);font-size:12px;letter-spacing:0.08em;}
.cb-footer-meta a{color:var(--cb-ink-3);text-decoration:none;}
.cb-footer-meta a:hover{color:var(--cb-ink);}
.cb-footer-tag{color:var(--cb-ink-3);text-transform:uppercase;}
.cb-footer-tag .heart{color:var(--cb-accent);}
.cb-footer-hours{font-size:11px;color:var(--cb-ink-3);letter-spacing:0.06em;}
.feedback-row{display:flex;align-items:center;gap:8px;margin-top:8px;padding-top:8px;border-top:1px solid var(--cb-line);}
.feedback-label{font-size:11px;color:var(--cb-ink-3);font-family:'Sora',sans-serif;}

a{transition:color 0.2s;}
a:hover{color:var(--cb-accent)!important;}
::-webkit-scrollbar{width:10px;height:10px;}
::-webkit-scrollbar-thumb{background:var(--cb-accent)!important;border-radius:100px;}
::-webkit-scrollbar-track{background:var(--cb-surface-2);}

#MainMenu,footer,header{visibility:hidden;}
.stDeployButton{display:none;}
</style>
""", unsafe_allow_html=True)

# Subtle warm brand atmosphere on the dark canvas — faint, static glows
st.markdown("""
<style>
#cb-glow-bl{
    position:fixed;bottom:-180px;left:-180px;
    width:620px;height:620px;border-radius:50%;
    background:radial-gradient(circle,rgba(255,158,27,0.10) 0%,transparent 70%);
    pointer-events:none;z-index:0;
}
#cb-glow-tr{
    position:fixed;top:-150px;right:-150px;
    width:520px;height:520px;border-radius:50%;
    background:radial-gradient(circle,rgba(255,158,27,0.07) 0%,transparent 70%);
    pointer-events:none;z-index:0;
}
</style>
<div id="cb-glow-bl"></div>
<div id="cb-strip">Cosmic Byte · AI Support</div>
<div id="cb-glow-tr"></div>
""", unsafe_allow_html=True)


def get_secret(key, default=""):
    """Read from env vars (Render) or st.secrets (Streamlit Cloud)."""
    val = os.environ.get(key)
    if val:
        return val
    try:
        return st.secrets[key]
    except Exception:
        return default

client = anthropic.Anthropic(api_key=get_secret("ANTHROPIC_API_KEY"))

# ── CONSTANTS ──
CSV_COLUMNS = ["Date", "Time", "Session ID", "Source", "Product", "Customer Message", "AI Response", "Feedback", "Feedback Note", "Image Thumbnails", "Client IP"]
DIGEST_EMAIL = "thecosmicbyte2017@gmail.com"

# ── DISK PERSISTENCE (v2.17.0) ──────────────────────────────────────────
# Conversation log persists across Render restarts/redeploys via a
# Render persistent disk mounted at PERSISTENT_DATA_DIR (default
# /var/data). If the disk isn't mounted, the portal still runs but
# logs only in memory and prints a loud startup warning.
#
# File layout on disk:
#   {PERSISTENT_DATA_DIR}/support_log.jsonl   -- one JSON row per line
#   {PERSISTENT_DATA_DIR}/digest_state.json   -- last digest send date
#
# JSONL was chosen over CSV/SQLite because:
#   - Append-only writes are simple and atomic under a lock.
#   - Each line is a self-contained JSON record (easy to inspect/grep).
#   - The Image Thumbnails column already stores JSON, so no double
#     encoding gymnastics.
#   - Schema changes don't require migration (new fields = new keys
#     on new rows; missing keys = .get() with default on read).
PERSISTENT_DATA_DIR = os.environ.get("CB_DATA_DIR", "/var/data")

def _disk_persistence_enabled():
    """True iff the persistent data dir exists and is writable.
    Checked once at module load to set LOG_FILE_PATH / DIGEST_STATE_PATH."""
    try:
        return os.path.isdir(PERSISTENT_DATA_DIR) and os.access(PERSISTENT_DATA_DIR, os.W_OK)
    except Exception:
        return False

if _disk_persistence_enabled():
    LOG_FILE_PATH = os.path.join(PERSISTENT_DATA_DIR, "support_log.jsonl")
    DIGEST_STATE_PATH = os.path.join(PERSISTENT_DATA_DIR, "digest_state.json")
    HISTORY_FILE_PATH = os.path.join(PERSISTENT_DATA_DIR, "chat_history.json")  # v2.18.0
    # v2.28.1: routed through _log_once_per_process to avoid per-rerun spam.
    _log_once_per_process(f"[support_portal_v2] persistent disk OK at {PERSISTENT_DATA_DIR} -- conversation log and chat history will survive restarts")
else:
    LOG_FILE_PATH = None
    DIGEST_STATE_PATH = None
    HISTORY_FILE_PATH = None  # v2.18.0
    _log_once_per_process(f"[support_portal_v2] WARNING: persistent disk NOT mounted at {PERSISTENT_DATA_DIR} -- conversation log AND chat history will be LOST on restart. To enable persistence, attach a Render persistent disk at this mount path (Render dashboard -> Settings -> Disks -> Add Disk).")

# v2.24.0: optional fetch of new Discord rows from the bot's HTTP API.
# Set both to enable; leave either unset to fall back to local-only
# behaviour (identical to v2.23.x).
BOT_API_URL = (os.environ.get("BOT_API_URL", "") or "").rstrip("/")
BOT_API_SECRET = os.environ.get("BOT_API_SECRET", "") or ""
BOT_API_TIMEOUT_S = float(os.environ.get("BOT_API_TIMEOUT_S", "10") or "10")
BOT_API_CACHE_TTL_S = float(os.environ.get("BOT_API_CACHE_TTL_S", "30") or "30")
BOT_API_FETCH_LIMIT = int(os.environ.get("BOT_API_FETCH_LIMIT", "1000") or "1000")
if BOT_API_URL and BOT_API_SECRET:
    # v2.28.1: routed through _log_once_per_process to avoid per-rerun spam.
    _log_once_per_process(f"[support_portal_v2] bot API merge enabled -> {BOT_API_URL}")
elif BOT_API_URL or BOT_API_SECRET:
    # Half-configured: log loudly because partial config silently disables
    # the merge layer and is easy to miss.
    _log_once_per_process(
        "[support_portal_v2] WARNING: bot API merge is HALF-CONFIGURED. "
        "Set BOTH BOT_API_URL and BOT_API_SECRET, or NEITHER. "
        "Discord rows from the VPS bot will NOT be visible in the admin "
        "dashboard until this is fixed."
    )
else:
    _log_once_per_process("[support_portal_v2] bot API merge disabled (BOT_API_URL/BOT_API_SECRET not set)")

# Lock guarding ALL disk reads/writes for the log files. Concurrent
# Streamlit reruns can call log_conversation / update_feedback at the
# same time; without this lock, a row with image thumbnails (>4KB)
# could be split across an interleaved append.
_log_disk_lock = threading.Lock()

def _load_log_from_disk_unlocked():
    """Read the full log file into a list of dicts WITHOUT acquiring
    _log_disk_lock. The caller is responsible for holding the lock.

    v2.23.2: factored out so log_conversation can do an atomic
    read-modify-write cycle (load → sync cache → append new row to cache
    and disk) under a single lock acquisition. Without this, two
    concurrent log_conversation calls could refresh-then-append in
    interleaved order and produce a cache vs disk row-position mismatch
    -- which would point the in-chat 👍/👎 buttons at the wrong row.

    Returns [] for missing/unmounted/unreadable file. Backfills missing
    Source="web" on pre-v2.22.0 rows. Does NOT print a load summary --
    that's _load_log_from_disk's job (and would spam the logs if printed
    on every log_conversation call)."""
    if LOG_FILE_PATH is None:
        return []
    if not os.path.exists(LOG_FILE_PATH):
        return []
    rows = []
    skipped = 0
    try:
        with open(LOG_FILE_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    skipped += 1
                    continue
        # v2.22.0: backfill Source on pre-v2.22.0 rows.
        for r in rows:
            if "Source" not in r:
                r["Source"] = "web"
        if skipped:
            print(f"[support_portal_v2] WARNING: skipped {skipped} corrupted line(s) while loading log from {LOG_FILE_PATH}", flush=True)
    except Exception as e:
        print(f"[support_portal_v2] WARNING: log file read failed: {e} -- starting with empty log", flush=True)
        return []
    return rows

def _load_log_from_disk():
    """Read the full log file into a list of dicts. Skip corrupted
    lines with a warning rather than failing module import. Returns
    [] if the file doesn't exist (cold start with new disk) or if
    disk persistence is off.

    v2.23.2: now wraps _load_log_from_disk_unlocked() with the disk
    lock and the load-summary print. Behaviour is identical to the
    pre-v2.23.2 version from the caller's perspective."""
    if LOG_FILE_PATH is None:
        return []
    if not os.path.exists(LOG_FILE_PATH):
        return []
    with _log_disk_lock:
        rows = _load_log_from_disk_unlocked()
    print(f"[support_portal_v2] loaded {len(rows)} conversation row(s) from {LOG_FILE_PATH}", flush=True)
    return rows

def _append_log_to_disk(row):
    """Append a single row as one JSON line. No-op if disk persistence
    is off. Errors are logged but never raised -- the portal must keep
    serving customers even if the disk write fails."""
    if LOG_FILE_PATH is None:
        return
    try:
        line = json.dumps(row, ensure_ascii=False) + "\n"
        with _log_disk_lock:
            with open(LOG_FILE_PATH, "a", encoding="utf-8") as f:
                f.write(line)
    except Exception as e:
        print(f"[support_portal_v2] WARNING: log append failed: {e}", flush=True)

def _rewrite_log_to_disk(all_rows):
    """Rewrite the full log file (used when an existing row is updated
    in place, e.g. for feedback). Writes to a tmp file then os.replace
    onto the real path -- atomic on POSIX."""
    if LOG_FILE_PATH is None:
        return
    try:
        tmp_path = LOG_FILE_PATH + ".tmp"
        with _log_disk_lock:
            with open(tmp_path, "w", encoding="utf-8") as f:
                for r in all_rows:
                    f.write(json.dumps(r, ensure_ascii=False) + "\n")
            os.replace(tmp_path, LOG_FILE_PATH)
            # v2.40.0: the cache IS the file now; record the new size so the
            # incremental sync does not try to tail-read from a stale offset.
            get_shared_store()["log_disk_offset"] = _current_log_file_size()
            _bump_log_version()
    except Exception as e:
        print(f"[support_portal_v2] WARNING: log rewrite failed: {e}", flush=True)

def _load_digest_state():
    """Return the last digest-sent date as a date object, or today's
    date if the state file doesn't exist or can't be parsed."""
    if DIGEST_STATE_PATH is None or not os.path.exists(DIGEST_STATE_PATH):
        return datetime.now().date()
    try:
        with _log_disk_lock:
            with open(DIGEST_STATE_PATH, "r", encoding="utf-8") as f:
                d = json.load(f)
        iso = d.get("last_digest_date")
        if iso:
            return datetime.fromisoformat(iso).date()
    except Exception as e:
        print(f"[support_portal_v2] WARNING: digest state read failed: {e}", flush=True)
    return datetime.now().date()

def _save_digest_state(date):
    """Persist the last-digest-sent date so a same-day Render restart
    doesn't trigger a duplicate digest send."""
    if DIGEST_STATE_PATH is None:
        return
    try:
        tmp_path = DIGEST_STATE_PATH + ".tmp"
        with _log_disk_lock:
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump({"last_digest_date": date.isoformat()}, f)
            os.replace(tmp_path, DIGEST_STATE_PATH)
    except Exception as e:
        print(f"[support_portal_v2] WARNING: digest state save failed: {e}", flush=True)

# ── SHARED LOG (cache_resource = shared across ALL sessions/iframes) ──

@st.cache_resource
def get_shared_store():
    """Single shared store — survives across all sessions on the same
    Render instance. As of v2.17.0, also rehydrates from disk on cold
    start so the log survives Render restarts/redeploys.

    The @st.cache_resource decorator means this runs ONCE per Render
    instance lifetime. Subsequent reads are served from RAM."""
    rows = _load_log_from_disk()
    return {
        "log": rows,
        "last_digest_date": _load_digest_state(),
        # v2.40.0: incremental-sync bookkeeping. log_disk_offset is the
        # byte position just past the last complete line we consumed from
        # LOG_FILE_PATH; log_version bumps on every cache mutation so
        # memoised views (get_merged_log) know when to rebuild.
        "log_disk_offset": _current_log_file_size(),
        "log_version": 0,
        "merged_cache": None,
    }

def _current_log_file_size():
    try:
        return os.path.getsize(LOG_FILE_PATH) if LOG_FILE_PATH and os.path.exists(LOG_FILE_PATH) else 0
    except OSError:
        return 0

def get_log():
    return get_shared_store()["log"]

def _bump_log_version():
    store = get_shared_store()
    store["log_version"] = store.get("log_version", 0) + 1
    store["merged_cache"] = None

def _sync_log_from_disk_unlocked():
    """v2.40.0: pull rows appended to LOG_FILE_PATH since the last sync
    WITHOUT re-parsing the whole file. Caller must hold _log_disk_lock.

    Reads only the bytes between the remembered offset and the current
    file size, and consumes complete lines only (a line still being
    written by a concurrent appender is left for the next sync).
    Safety: if the file shrank, or the byte at the offset is not the
    start of a JSON object, something rewrote the file behind our back
    -> fall back to a full reload. Returns the shared cached list."""
    store = get_shared_store()
    cached = store["log"]
    if LOG_FILE_PATH is None or not os.path.exists(LOG_FILE_PATH):
        return cached
    try:
        size = os.path.getsize(LOG_FILE_PATH)
    except OSError:
        return cached
    offset = store.get("log_disk_offset", 0)
    if size == offset:
        return cached
    if size > offset:
        try:
            with open(LOG_FILE_PATH, "rb") as f:
                f.seek(offset)
                chunk = f.read(size - offset)
        except Exception as e:
            print(f"[support_portal_v2] WARNING: incremental log read failed: {e}", flush=True)
            return cached
        head = chunk.lstrip()[:1]
        if head in (b"{", b""):
            last_nl = chunk.rfind(b"\n")
            if last_nl == -1:
                return cached  # partial line in flight; retry next sync
            text = chunk[:last_nl + 1].decode("utf-8", errors="replace")
            added = 0
            for line in text.splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if "Source" not in r:
                    r["Source"] = "web"
                cached.append(r)
                added += 1
            store["log_disk_offset"] = offset + last_nl + 1
            if added:
                _bump_log_version()
            return cached
    # File shrank or offset not on a line boundary: full reload (rare).
    fresh = _load_log_from_disk_unlocked()
    cached.clear()
    cached.extend(fresh)
    store["log_disk_offset"] = size
    _bump_log_version()
    print(f"[support_portal_v2] log cache fully reloaded ({len(fresh)} rows) -- file changed outside append path", flush=True)
    return cached

def _refresh_cached_log_from_disk():
    """v2.23.2: Rehydrate the cache_resource shared log from disk in place
    so all in-memory readers (callers of get_log()) see Discord-bot-written
    rows that arrived after the portal cold-started.

    Atomic: load + cache-sync happen under a single _log_disk_lock
    acquisition so a concurrent disk write can't slip in between the read
    and the cache update.

    The cached list is mutated in place (clear + extend) rather than
    rebound, so any concurrent caller that already grabbed a reference to
    the list still appends into the shared object instead of an orphaned
    copy.

    Returns the refreshed cached list, or None if disk persistence is off
    (caller should fall back to get_log()).
    """
    if LOG_FILE_PATH is None:
        return None
    # v2.40.0: incremental sync instead of a full re-parse.
    with _log_disk_lock:
        return _sync_log_from_disk_unlocked()


# ── v2.24.0: REMOTE DISCORD-ROW FETCH FROM THE BOT ─────────────────
# After the discord bot moved off Render onto a Hetzner VPS, the
# portal can no longer read the bot's log file directly. The bot
# exposes GET /log/recent (Bearer auth) and we fetch from it whenever
# admin / digest code wants the unified view. Cached for ~30s to
# avoid hammering the bot per-rerun (Streamlit reruns the script on
# every interaction).
#
# Caching strategy: single-entry @st.cache_resource holder. Stores
# (rows, fetched_at, last_error). On expiry, attempts a re-fetch; on
# failure, returns the previously cached rows (potentially stale)
# with the error logged. This avoids blanking out the admin view on
# every transient hiccup.
@st.cache_resource
def _bot_api_fetch_cache():
    """Single-instance cache holder for the bot API fetch.
    Lives for the Render container's lifetime."""
    return {"rows": [], "fetched_at": 0.0, "last_error": None}


def _fetch_remote_discord_rows(force=False):
    """Fetch recent rows from the bot's /log/recent endpoint.

    Returns a list of row dicts (each with `_remote: True` set so
    callers can distinguish them from local rows). Returns the
    previously-cached rows on transient errors -- a single bot blip
    shouldn't blank out the admin dashboard.

    No-op (returns []) when BOT_API_URL or BOT_API_SECRET is unset:
    portal behaves identically to v2.23.x.

    Cached: refreshed at most once per BOT_API_CACHE_TTL_S seconds
    unless `force=True`.
    """
    if not BOT_API_URL or not BOT_API_SECRET:
        return []
    cache = _bot_api_fetch_cache()
    now = time.time()
    if not force and (now - cache["fetched_at"]) < BOT_API_CACHE_TTL_S:
        return cache["rows"]
    try:
        resp = requests.get(
            f"{BOT_API_URL}/log/recent",
            params={"limit": BOT_API_FETCH_LIMIT},
            headers={"Authorization": f"Bearer {BOT_API_SECRET}"},
            timeout=BOT_API_TIMEOUT_S,
        )
        if resp.status_code == 401:
            # Wrong secret -- log and bail. Don't update the cache so
            # the operator's misconfiguration is visible (admin view
            # silently misses Discord rows until fixed).
            print(
                "[support_portal_v2] WARNING: bot API returned 401 -- "
                "BOT_API_SECRET on portal does not match LOG_API_SECRET on bot. "
                "Discord rows from VPS will not appear until this is fixed.",
                flush=True,
            )
            cache["last_error"] = "auth"
            cache["fetched_at"] = now  # back off retries to TTL cadence
            return cache["rows"]
        resp.raise_for_status()
        data = resp.json() or {}
        raw_rows = data.get("rows", [])
        if not isinstance(raw_rows, list):
            raise ValueError(f"bot returned non-list rows ({type(raw_rows).__name__})")
        # Mark each row as remote so write-side code can identify it.
        # Mutating the dicts here is safe: we just decoded them from
        # JSON; nothing else holds a reference.
        for r in raw_rows:
            if isinstance(r, dict):
                r["_remote"] = True
        # Keep only valid dict rows. Anything else is bot bug or schema
        # mismatch; skip silently rather than crashing the admin view.
        rows = [r for r in raw_rows if isinstance(r, dict)]
        cache["rows"] = rows
        cache["fetched_at"] = now
        cache["last_error"] = None
        return rows
    except Exception as e:
        # Network/parse error. Log and return whatever we had cached
        # (could be empty on cold start). DON'T overwrite cache["rows"]
        # so a brief outage doesn't drop us back to no-Discord-data.
        print(
            f"[support_portal_v2] WARNING: bot API fetch failed: {type(e).__name__}: {e} "
            f"(returning {len(cache['rows'])} cached row(s))",
            flush=True,
        )
        cache["last_error"] = str(e)
        cache["fetched_at"] = now  # back off retries to TTL cadence
        return cache["rows"]


def _row_dedup_key(row):
    """Stable identity for a conversation row, used to deduplicate
    when local + remote logs overlap (e.g. pre-migration Discord rows
    that exist in BOTH the portal's local /var/data file AND the
    bot's VPS log if the bot was started with carried-over history).

    Session ID + Date + Time + first 50 chars of customer message.
    Different rows could in theory hash the same if the same session
    sent two identical messages in the same minute -- vanishingly
    rare, and the merge gracefully drops the duplicate either way."""
    return (
        row.get("Session ID", ""),
        row.get("Date", ""),
        row.get("Time", ""),
        (row.get("Customer Message", "") or "")[:50],
    )


# ── IST DISPLAY TIMEZONE (v2.29.0) ──────────────────────────────────
# All log rows are stored on disk with Date/Time in the server's local
# timezone (UTC -- the default for the Render container and for the
# Hetzner Cloud VPS that hosts the Discord bot). For the admin dashboard
# display we want India Standard Time (UTC+5:30) so the operator (in
# Pune) doesn't have to do mental arithmetic on every timestamp.
#
# Strategy: convert UTC -> IST at the get_merged_log() read layer.
# Storage on disk stays in UTC -- this keeps existing log rows valid,
# avoids a migration step, and means the bot doesn't need a code change
# (so no extra Discord-bot restart). All downstream code (sort, calendar
# week/month/day grouping, expander labels, CSV export of displayed
# values) automatically operates in IST because Date/Time fields are
# already IST by the time anything reads them.
#
# If the server ever runs in a non-UTC timezone, this conversion will
# silently produce wrong values. As a defensive measure each converted
# row gets a `_tz_converted` marker so the function is idempotent even
# if get_merged_log() is called multiple times within a single Streamlit
# rerun.
IST = timezone(timedelta(hours=5, minutes=30))

def _convert_row_to_ist(row):
    """Convert one row's Date/Time fields from server-UTC to IST, in place.
    Idempotent: sets `_tz_converted = True` so re-application is a no-op.
    Defensive: silently leaves the row unchanged on any parse error so a
    single malformed row can't crash the dashboard."""
    if row.get("_tz_converted"):
        return row
    date_str = row.get("Date", "")
    time_str = row.get("Time", "")
    if not date_str or not time_str:
        row["_tz_converted"] = True
        return row
    try:
        utc_dt = datetime.strptime(f"{date_str} {time_str}", "%d %b %Y %H:%M")
        utc_dt = utc_dt.replace(tzinfo=timezone.utc)
        ist_dt = utc_dt.astimezone(IST)
        row["Date"] = ist_dt.strftime("%d %b %Y")
        row["Time"] = ist_dt.strftime("%H:%M")
    except Exception:
        pass
    row["_tz_converted"] = True
    return row


def _row_sort_key(row):
    """Key for chronological sort. Date format is `dd Mon YYYY`,
    Time is `HH:MM`. Falls back to datetime.min on any parse error
    so a malformed row sorts to the top instead of crashing the sort."""
    try:
        return datetime.strptime(
            f"{row.get('Date','')} {row.get('Time','')}",
            "%d %b %Y %H:%M",
        )
    except Exception:
        return datetime.min


def get_merged_log(force_remote=False):
    """Return local rows + remote Discord rows from the VPS bot,
    deduplicated and sorted chronologically. Used by the admin
    dashboard, daily digest, CSV export, and bulk photo export
    starting in v2.24.0.

    Local rows win on overlap (so pre-migration Discord rows keep
    whatever feedback Ronak set on them via the chat-side 👍/👎).

    Note: this is for READ paths. WRITE paths (log_conversation
    appending a Web row, update_feedback updating a Web row by
    index) continue to use get_log() against the local cache --
    they only ever mutate local rows, so they don't need remote
    data. Never pass an index from get_merged_log() into
    update_feedback() -- the local-cache index won't match.
    """
    # v2.40.0: (1) sync new rows cheaply, (2) memoise the merged view so a
    # rerun that changed nothing costs a dict lookup, not a 15k-row copy
    # + sort, (3) build from SHALLOW COPIES so the IST conversion never
    # mutates the cached UTC rows (which update_feedback writes to disk).
    _refresh_cached_log_from_disk()
    store = get_shared_store()
    local_src = get_log()
    remote = _fetch_remote_discord_rows(force=force_remote)
    fetch_cache = _bot_api_fetch_cache()
    key = (store.get("log_version", 0), len(local_src), fetch_cache.get("fetched_at", 0.0), len(remote))
    mc = store.get("merged_cache")
    if mc is not None and mc.get("key") == key:
        return mc["rows"]
    seen_keys = set()
    merged = []
    for r in local_src:
        seen_keys.add(_row_dedup_key(r))
        merged.append(dict(r))
    for r in remote:
        if _row_dedup_key(r) in seen_keys:
            continue
        merged.append(dict(r))
    # v2.29.0: convert each merged row's stored UTC Date/Time to IST
    # (on the copies). MUST happen BEFORE the sort so the sort key
    # compares IST values consistently across local + remote rows.
    for r in merged:
        _convert_row_to_ist(r)
    if remote:
        merged.sort(key=_row_sort_key)
    store["merged_cache"] = {"key": key, "rows": merged}
    return merged


# ── BROWSER-PERSISTENT CHAT HISTORY (v2.12.0) ──
# Server-ephemeral; per-product; 7-day expiry. See the v2.12.0 changelog
# entry at the top of this file for the full design rationale.
HISTORY_EXPIRY_DAYS = 7
HISTORY_COOKIE_NAME = "cb_bid"

# ── ADMIN AUTH PERSISTENCE (v2.13.0) ──
# Cookie-based admin auth so a hard refresh doesn't kick the operator out.
# Token is an HMAC-SHA256 of the expiry timestamp, keyed by ADMIN_PASSWORD.
# Stateless: the same HMAC re-verifies after a Render restart because
# ADMIN_PASSWORD lives in env/secrets, not in-memory state.
ADMIN_AUTH_COOKIE_NAME = "cb_admin_auth"
ADMIN_AUTH_DURATION_HOURS = 8

def _make_admin_auth_token(password):
    """Mint a signed token. Format: '<expiry_iso>|<hmac_hex>'."""
    expiry = datetime.now() + timedelta(hours=ADMIN_AUTH_DURATION_HOURS)
    expiry_iso = expiry.isoformat()
    sig = hmac.new(
        password.encode(),
        expiry_iso.encode(),
        hashlib.sha256,
    ).hexdigest()
    return f"{expiry_iso}|{sig}"

def _verify_admin_auth_token(token, password):
    """Return True iff `token` is well-formed, unexpired, and HMAC-valid
    against `password`. Defensive against any parse error."""
    if not token or "|" not in token:
        return False
    try:
        expiry_iso, sig = token.split("|", 1)
        expiry = datetime.fromisoformat(expiry_iso)
        if datetime.now() > expiry:
            return False
        expected_sig = hmac.new(
            password.encode(),
            expiry_iso.encode(),
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(sig, expected_sig)
    except Exception:
        return False

@st.cache_resource
def get_history_store():
    """Per-(browser_id, product) chat history. As of v2.18.0, persists
    across Render restarts via a JSON file on the persistent disk
    (chat_history.json), so a customer's previous thread is restored
    on revisit even after a redeploy. Each entry:
        {"messages": list[dict], "updated_at": datetime}
    The @st.cache_resource decorator means the disk read happens once
    per Render instance lifetime; subsequent reads are served from RAM."""
    return _load_history_from_disk()

# ── CHAT HISTORY DISK PERSISTENCE (v2.18.0) ──
# Lock guarding chat_history.json reads/writes. Separate from
# _log_disk_lock (which guards support_log.jsonl + digest_state.json)
# so a chat-history rewrite doesn't block a conversation-log append.
_history_disk_lock = threading.Lock()

def _load_history_from_disk():
    """Return the in-memory store dict, rehydrated from disk. Empty dict
    on cold-start with no file, on parse failure, or if disk is not
    mounted. Tuple keys (bid, product) are reconstructed from the bid +
    product fields stored in each entry. Expired entries (older than
    HISTORY_EXPIRY_DAYS) are dropped on load -- matches the eviction
    policy of _purge_expired so we don't restore stale threads."""
    if HISTORY_FILE_PATH is None or not os.path.exists(HISTORY_FILE_PATH):
        return {}
    try:
        with _history_disk_lock:
            with open(HISTORY_FILE_PATH, "r", encoding="utf-8") as f:
                d = json.load(f)
        out = {}
        skipped = 0
        evicted = 0
        for entry in d.get("entries", []):
            try:
                bid = entry["bid"]
                product = entry["product"]
                updated_at = datetime.fromisoformat(entry["updated_at"])
            except (KeyError, ValueError, TypeError):
                skipped += 1
                continue
            if datetime.now() - updated_at >= timedelta(days=HISTORY_EXPIRY_DAYS):
                evicted += 1
                continue
            out[(bid, product)] = {
                "messages": entry.get("messages", []),
                "updated_at": updated_at,
            }
        if skipped:
            print(f"[support_portal_v2] WARNING: skipped {skipped} malformed chat history entry(s) on load", flush=True)
        print(f"[support_portal_v2] loaded {len(out)} chat history entry(s) from {HISTORY_FILE_PATH} (evicted {evicted} expired)", flush=True)
        return out
    except Exception as e:
        print(f"[support_portal_v2] WARNING: chat history file read failed: {e} -- starting with empty history", flush=True)
        return {}

def _save_history_to_disk(store):
    """Persist the entire chat history store to disk (atomic full
    rewrite via tmp + os.replace, under the lock). No-op if disk is
    not mounted. Errors are logged but never raised -- the portal must
    keep serving customers even if a disk write fails.

    v2.23.2: build the entries list INSIDE the lock. Previously the
    `for (bid, product), v in store.items()` iteration happened before
    the `with _history_disk_lock:` block, which meant a concurrent
    request mutating the store mid-iteration could trip
    `RuntimeError: dictionary changed size during iteration`. The
    broad except below caught it, so customers never saw the error,
    but every such race silently dropped a chat-history save.
    """
    if HISTORY_FILE_PATH is None:
        return
    try:
        tmp_path = HISTORY_FILE_PATH + ".tmp"
        with _history_disk_lock:
            entries = []
            for (bid, product), v in store.items():
                updated_at = v.get("updated_at", datetime.now())
                entries.append({
                    "bid": bid,
                    "product": product,
                    "messages": v.get("messages", []),
                    "updated_at": updated_at.isoformat() if hasattr(updated_at, "isoformat") else str(updated_at),
                })
            payload = {"entries": entries}
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False)
            os.replace(tmp_path, HISTORY_FILE_PATH)
    except Exception as e:
        print(f"[support_portal_v2] WARNING: chat history disk save failed: {e}", flush=True)

def _strip_images_for_history(messages):
    """Clone the message list with image payloads removed. If a message had
    images attached, append a small inline placeholder so the rehydrated
    conversation still reads coherently when the customer scrolls back.
    log_idx is preserved when present so feedback widget keys remain stable."""
    out = []
    for m in messages:
        if not m.get("content"):
            continue
        clean = {"role": m["role"], "content": m["content"]}
        if m.get("images"):
            clean["content"] = clean["content"] + "\n\n*[image attached in original message]*"
        if "log_idx" in m:
            clean["log_idx"] = m["log_idx"]
        out.append(clean)
    return out

def _load_history(browser_id, product):
    """Return the entry for (browser_id, product) if alive (within
    HISTORY_EXPIRY_DAYS), else None. Lazily evicts expired entries on access."""
    store = get_history_store()
    entry = store.get((browser_id, product))
    if not entry:
        return None
    age = datetime.now() - entry.get("updated_at", datetime.min)
    if age >= timedelta(days=HISTORY_EXPIRY_DAYS):
        store.pop((browser_id, product), None)
        return None
    return entry

def _save_history(browser_id, product, messages):
    """Persist the conversation. No-op for empty message lists.
    v2.18.0: also persists to disk so the thread survives Render restarts."""
    if not messages:
        return
    store = get_history_store()
    store[(browser_id, product)] = {
        "messages": _strip_images_for_history(messages),
        "updated_at": datetime.now(),
    }
    _save_history_to_disk(store)

def _clear_history(browser_id, product=None):
    """Drop history for one product (if `product` given) or for the entire
    browser_id. v2.18.0: also persists the cleared state to disk."""
    store = get_history_store()
    if product is None:
        for k in list(store.keys()):
            if k[0] == browser_id:
                store.pop(k, None)
    else:
        store.pop((browser_id, product), None)
    _save_history_to_disk(store)

def _purge_expired():
    """Sweep expired entries from the store. Runs once per page load. Cheap
    because the store is small (one entry per active (browser, product)).
    v2.18.0: persists to disk only if something was actually evicted, so a
    quiet page load does not cause a disk write."""
    store = get_history_store()
    cutoff = datetime.now() - timedelta(days=HISTORY_EXPIRY_DAYS)
    expired = [k for k, v in store.items() if v.get("updated_at", datetime.min) < cutoff]
    if not expired:
        return
    for k in expired:
        store.pop(k, None)
    _save_history_to_disk(store)

def _get_client_ip():
    """Best-effort client IP from request headers. Reads X-Forwarded-For from
    st.context.headers (set by Streamlit Cloud and most managed proxies); the
    first entry in the comma-separated list is the original client. Falls back
    to X-Real-IP, then to "". Wrapped in try/except so any Streamlit version
    quirk or bare-metal deployment without a reverse proxy degrades to "".
    """
    try:
        ctx = getattr(st, "context", None)
        if ctx is None:
            return ""
        headers = getattr(ctx, "headers", None)
        if headers is None:
            return ""
        for key in ("X-Forwarded-For", "x-forwarded-for"):
            v = headers.get(key)
            if v:
                return v.split(",")[0].strip()
        for key in ("X-Real-IP", "x-real-ip"):
            v = headers.get(key)
            if v:
                return v.strip()
        return ""
    except Exception:
        return ""

def _make_thumbnails_for_log(images):
    """Resize each uploaded image to a 400px-wide JPEG (quality 75), base64-encode,
    and return a JSON-serializable list of {name, data} dicts.
    Used to persist a viewable thumbnail in the conversation log so admin can
    review what customers attached. Skips silently on per-image errors so a
    bad image never breaks logging."""
    if not images:
        return ""
    thumbs = []
    MAX_W = 400
    for img in images:
        try:
            raw = base64.b64decode(img["data"])
            with _PILImage.open(_io.BytesIO(raw)) as pil:
                # Convert RGBA / palette / etc. to RGB so we can save as JPEG.
                if pil.mode != "RGB":
                    pil = pil.convert("RGB")
                w, h = pil.size
                if w > MAX_W:
                    new_h = int(h * MAX_W / w)
                    pil = pil.resize((MAX_W, new_h), _PILImage.LANCZOS)
                out = _io.BytesIO()
                pil.save(out, format="JPEG", quality=75, optimize=True)
                thumbs.append({
                    "name": img.get("name", "image"),
                    "data": base64.b64encode(out.getvalue()).decode("ascii"),
                })
        except Exception:
            # Bad image -- skip the thumbnail but don't break logging
            continue
    if not thumbs:
        return ""
    return json.dumps(thumbs)

def log_conversation(session_id, product, user_msg, ai_response, images=None, client_ip="", source="web"):
    now = datetime.now()
    row = {
        "Date": now.strftime("%d %b %Y"),
        "Time": now.strftime("%H:%M"),
        "Session ID": session_id,
        "Source": source,
        "Product": product,
        "Customer Message": user_msg,
        "AI Response": ai_response,
        "Feedback": "",
        "Feedback Note": "",
        "Image Thumbnails": _make_thumbnails_for_log(images),
        "Client IP": client_ip,
    }
    # v2.23.2: do the full read-modify-write cycle under a single
    # _log_disk_lock acquisition so:
    #   (a) any Discord rows that arrived since cache cold-start are
    #       picked up before we compute this row's index, and
    #   (b) two concurrent web log_conversation calls can't interleave
    #       cache and disk in different orders, which would mis-point
    #       the row_num returned to the in-chat 👍/👎 button (stored on
    #       the assistant message as msg["log_idx"], passed to
    #       update_feedback as row_idx).
    # The lock is contended for microseconds at our row volume, so the
    # serialization cost is invisible.
    if LOG_FILE_PATH is not None:
        try:
            line = json.dumps(row, ensure_ascii=False) + "\n"
            cached = get_shared_store()["log"]
            with _log_disk_lock:
                # 1) v2.40.0: pick up anything appended since our last sync
                #    (incremental tail read, not a full re-parse).
                _sync_log_from_disk_unlocked()
                # 2) Append the new row to cache and disk. Order: cache
                #    first (cheap, in-memory), then disk (the durable record).
                cached.append(row)
                with open(LOG_FILE_PATH, "a", encoding="utf-8") as f:
                    f.write(line)
                store = get_shared_store()
                store["log_disk_offset"] = store.get("log_disk_offset", 0) + len(line.encode("utf-8"))
                _bump_log_version()
        except Exception as e:
            # Mirror the pre-v2.23.2 behaviour: never raise from the
            # logging path. The portal must keep serving customers even
            # if the disk write fails. The cache still got the row, so
            # the assistant response renders correctly; the row is just
            # not durably persisted for this turn.
            print(f"[support_portal_v2] WARNING: log append failed: {e}", flush=True)
    else:
        # Dev fallback: no persistent disk. Same as pre-v2.23.2.
        get_log().append(row)
    return len(get_log()) - 1

def update_feedback(row_idx, feedback, note=""):
    # v2.23.0: re-read the log from disk before mutating, so we don't blow
    # away Discord-bot-written rows that landed between the admin's last
    # page render and this feedback click. Discord rows live on disk only
    # (the bot is a separate process), and a naive _rewrite_log_to_disk()
    # from our stale in-memory copy would delete them.
    #
    # Index stability: row_idx came from the last admin render. New rows
    # (web or discord) are always appended to the END of the JSONL file,
    # so existing indices still point to the same rows even after appends.
    # The disk-truth read here picks up any new appends and preserves them
    # through the rewrite.
    #
    # v2.23.2: use _refresh_cached_log_from_disk() so the cache_resource
    # shared list (returned by get_log()) is also updated. The previous
    # `st.session_state.log = log` only updated per-session state; readers
    # of get_log() -- in particular log_conversation's row_num computation --
    # were left looking at a stale list. Mutating the cached list in place
    # also means the feedback we apply below lands on the SAME object the
    # cache exposes, so subsequent get_log() reads see it without another
    # disk roundtrip.
    #
    # No-op fallback: if disk persistence is off (LOG_FILE_PATH is None,
    # e.g. dev environment without /var/data), _refresh_cached_log_from_disk
    # returns None -- in that case fall back to the in-memory log so we
    # don't silently drop the feedback.
    refreshed = _refresh_cached_log_from_disk()
    log = refreshed if refreshed is not None else get_log()
    if row_idx is not None and 0 <= row_idx < len(log):
        log[row_idx]["Feedback"] = feedback
        log[row_idx]["Feedback Note"] = note
        _bump_log_version()
        # v2.17.0: rewrite the on-disk log so the feedback persists too.
        # Full rewrite is fine at our volume (<10K rows = milliseconds).
        # No-op if persistent disk isn't mounted.
        _rewrite_log_to_disk(log)

# ── EMAIL HELPERS ──
def build_csv_bytes(rows):
    # v2.24.0: extrasaction='ignore' so v2.24.0+ rows tagged with the
    # internal _remote marker (added by _fetch_remote_discord_rows) don't
    # break CSV export with a ValueError. Default 'raise' would crash on
    # any extra key. CSV_COLUMNS is explicit, so future internal markers
    # also stay out of the CSV without further changes here.
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS, extrasaction='ignore')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode("utf-8")

def build_images_zip(rows):
    """Bundle every thumbnail in `rows` into an in-memory ZIP.
    Folder structure inside the archive: {date}_{session_id}/{NN}_{name}.jpg
    where NN is the per-conversation image index (zero-padded 2 digits).
    Returns (zip_bytes, image_count, conversation_count). If no images are
    found across the rows, returns (None, 0, 0)."""
    buf = io.BytesIO()
    image_count = 0
    convo_count = 0
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for r in rows:
            thumbs_raw = r.get("Image Thumbnails", "")
            if not thumbs_raw:
                continue
            try:
                thumbs = json.loads(thumbs_raw)
            except (json.JSONDecodeError, TypeError):
                continue
            if not thumbs:
                continue
            convo_count += 1
            # Folder name: "07-May-2026_e30e4078"  -> sorts chronologically
            # when extracted, sessions stay grouped.
            date_str = r.get("Date", "unknown").replace(" ", "-")
            session = r.get("Session ID", "unknown") or "unknown"
            folder = f"{date_str}_{session}"
            for idx, t in enumerate(thumbs, start=1):
                try:
                    img_bytes = base64.b64decode(t["data"])
                    name = t.get("name", f"image_{idx}")
                    base_name = os.path.splitext(name)[0] or f"image_{idx}"
                    # Sanitise: strip path separators in case any slipped in.
                    base_name = base_name.replace("/", "_").replace("\\", "_")
                    arcname = f"{folder}/{idx:02d}_{base_name}.jpg"
                    zf.writestr(arcname, img_bytes)
                    image_count += 1
                except Exception:
                    # Bad image -- skip it but keep going on the rest
                    continue
    if image_count == 0:
        return None, 0, 0
    return buf.getvalue(), image_count, convo_count

def send_email_with_csv(csv_bytes, subject, recipient=DIGEST_EMAIL):
    try:
        gmail_user = get_secret("GMAIL_SENDER")
        gmail_app_pw = get_secret("GMAIL_APP_PASSWORD")
        msg = MIMEMultipart()
        msg["From"] = gmail_user
        msg["To"] = recipient
        msg["Subject"] = subject
        body = f"Hi,\n\nPlease find the Cosmic Byte support log attached.\n\nGenerated: {datetime.now().strftime('%d %b %Y %H:%M')}\nRows: {len(csv_bytes.splitlines()) - 1}\n\n- Cosmic Byte Support Bot"
        msg.attach(MIMEText(body, "plain"))
        part = MIMEBase("application", "octet-stream")
        part.set_payload(csv_bytes)
        encoders.encode_base64(part)
        filename = f"cosmic_byte_log_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
        part.add_header("Content-Disposition", f"attachment; filename={filename}")
        msg.attach(part)
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(gmail_user, gmail_app_pw)
            server.sendmail(gmail_user, recipient, msg.as_string())
        return True
    except Exception as e:
        return False

def auto_daily_digest():
    today = datetime.now().date()
    # v2.23.0: refresh log from disk so Discord conversations land in
    # the daily digest email. Without this, the digest would only contain
    # web conversations -- the Discord bot writes to disk only and never
    # touches the in-memory log.
    #
    # v2.23.2: the v2.23.0 fix was incomplete -- it set
    # `st.session_state.log = _load_log_from_disk()` but then iterated
    # `get_log()`, which returns the cache_resource shared list (a
    # different object). The shared list still didn't contain Discord
    # rows, so digest emails were dropping every Discord conversation.
    # Switch to the helper that mutates the cached list in place, and
    # iterate that list directly.
    #
    # v2.24.0: the local refresh is still needed (it picks up
    # historical Discord rows from /var/data on Render and any Web
    # rows the portal wrote), but the new Discord rows now live on
    # the VPS bot. Use get_merged_log() to combine local + remote.
    # When BOT_API_URL is unset, get_merged_log() degrades to local-
    # only and behaviour is identical to v2.23.2. We keep the local
    # cache refresh because (a) it makes st.session_state.log
    # accurate for any same-render Web feedback path, and (b)
    # get_merged_log() reads from the cache so the cache must be
    # current.
    # v2.40.0: this runs on EVERY Streamlit rerun. Do the cheap date check
    # FIRST -- the refresh + merge below used to execute unconditionally,
    # which (at 15k rows) was the single largest memory churn in the app.
    if today <= get_shared_store()["last_digest_date"]:
        return
    rows_source = get_merged_log()
    if today > get_shared_store()["last_digest_date"] and rows_source:
        yesterday = get_shared_store()["last_digest_date"].strftime("%d %b %Y")
        rows = [r for r in rows_source if r.get("Date") == yesterday]
        if rows:
            csv_bytes = build_csv_bytes(rows)
            send_email_with_csv(csv_bytes, f"Cosmic Byte Support Log - {yesterday}")
        get_shared_store()["last_digest_date"] = today
        # v2.17.0: persist the new digest date so a Render restart
        # later today doesn't trigger a duplicate digest send.
        # No-op if persistent disk isn't mounted.
        _save_digest_state(today)





QUICK_QUESTIONS = {
    "All Products": [
        "How do I connect to PC?",
        "Controller not detected in game",
        "How do I update firmware?",
        "Warranty claim process",
        "Button keeps auto-pressing",
    ],
    "Lumora": [
        "How do I connect via 2.4GHz?",
        "Check battery level",
        "Reset my controller",
        "Gyro not working",
        "Charging stopped",
    ],
    "Stellaris": [
        "How to enter gyro mode?",
        "Factory reset steps",
        "Trigger mode switch",
        "Macro not working",
        "LED indicator meaning",
    ],
    "Drakon": [
        "How does trigger lock work?",
        "Mouse mode setup",
        "Change magnetic cover",
        "Dongle storage location",
        "Joystick drift fix",
    ],
    "Ares Pro": [
        "Does my model support software?",
        "How to update firmware safely?",
        "M1/M2 macro setup",
        "LED colors meaning",
        "Vibration not working",
    ],
    "Ares": [
        "How do I connect to PC?",
        "Controller not detected in game",
        "How do I claim warranty?",
        "Joystick drift fix",
        "Vibration not working",
    ],
    "Nexus": [
        "How do I connect to PC?",
        "Controller not detected in game",
        "LED colors meaning",
        "Vibration not working",
        "Battery and storage tips",
    ],
    "Ares Wired": [
        "How do I connect to PC?",
        "Old game not detecting controller",
        "Does my model have Hall Effect?",
        "ABXY LED turned off",
        "Joystick drift fix",
    ],
    "Ares Wireless": [
        "How do I connect to PC?",
        "Controller not re-pairing with dongle",
        "Charging issue - fast charger",
        "Hall Effect - which batch?",
        "Controller keeps disconnecting",
    ],
    "Blitz Tri-Mode": [
        "How do I connect via Bluetooth?",
        "How to activate Steam mode?",
        "Gyro not working in 2.4GHz",
        "Macro setup",
        "Battery level check",
    ],
    "Blitz Wireless": [
        "How do I connect to PC?",
        "Old game not detecting controller",
        "How do I re-pair the dongle?",
        "Turbo setup and auto-turbo",
        "Is the Blitz Wireless discontinued?",
    ],
    "Eclipse": [
        "How do I connect to PC?",
        "Joystick resistance adjustment",
        "Gyro calibration",
        "Turbo setup",
        "Trigger travel switch",
    ],
    "Starforge": [
        "How do I connect to PC?",
        "How to replace joystick modules?",
        "Stick calibration after module swap",
        "What is NS mode?",
        "Gyro calibration",
    ],
    "Quantum": [
        "How to connect to PS4?",
        "Does it work on PS5?",
        "How to connect to PC?",
        "ML/MR macro setup",
        "Charging - what adapter to use?",
    ],
    "Stratos Xenon": [
        "How to connect to PS4?",
        "Does it work on PS5?",
        "Back button not working on PC",
        "How to connect wirelessly to PC?",
        "Mic not working",
    ],
    "Velox": [
        "How do I connect via 2.4GHz?",
        "DPI colors meaning",
        "Mouse cursor lagging",
        "Bluetooth device name to look for",
        "Battery draining fast",
    ],
    "Helios Mouse": [
        "How do I pair the dongle?",
        "Bluetooth pairing steps",
        "DPI adjustment",
        "Software download",
        "Mouse not detected",
    ],
    "Hypernova Mouse": [
        "How to pair the dongle?",
        "8000Hz polling system requirements",
        "Can I use a fast charger?",
        "How to charge the spare battery?",
        "Mouse cursor stuttering at 8000Hz",
    ],
    "Atlas Mouse": [
        "How do I connect via 2.4GHz?",
        "Bluetooth polling rate vs wired",
        "Software download",
        "DPI adjustment",
        "Mouse not detected",
    ],
    "Aether Mouse": [
        "How do I swap the battery?",
        "How do I connect via 2.4GHz?",
        "Does it support fast charging?",
        "DPI adjustment",
        "Mouse not detected",
    ],
    "Umbra Mouse": [
        "How do I connect via 2.4GHz?",
        "Bluetooth polling rate limitation",
        "DPI adjustment",
        "Mouse not detected",
        "Software download",
    ],
    "Firestorm Mouse": [
        "Is the Firestorm wireless?",
        "How do I change DPI?",
        "RGB not working",
        "Software download",
        "Buttons not responding",
    ],
    "Ignis Mouse": [
        "Does Ignis have RGB?",
        "How do I connect via 2.4GHz?",
        "Battery life - how long?",
        "DPI above 12000 - how?",
        "Mode switch not working",
    ],
    "Raptor Mouse": [
        "Does Raptor have Bluetooth?",
        "How do I connect via 2.4GHz?",
        "How do I change DPI?",
        "RGB setup",
        "Mouse cursor lagging",
    ],
    "Phantom TKL": [
        "How to connect via Bluetooth?",
        "How to switch between 3 Bluetooth devices?",
        "2.4G not connecting — how to re-pair?",
        "Battery draining fast",
        "How to change backlight effect?",
    ],
    "Phantom TKL Wired": [
        "How to swap switches?",
        "How to change backlight effects?",
        "FN key shortcuts list",
        "Windows key locked — how to unlock?",
        "WASD and arrows swapped — how to fix?",
    ],
    "Pandora": [
        "How to swap switches?",
        "How to change backlight?",
        "Windows key locked — how to unlock?",
        "Game mode shortcuts",
        "Custom backlight recording",
    ],
    "Vanth": [
        "How to swap switches?",
        "How to change backlight?",
        "Windows key locked — how to unlock?",
        "Game mode shortcuts",
        "Custom backlight recording",
    ],
    "Artemis Wireless": [
        "How to connect via Bluetooth?",
        "How to pair 2.4G dongle?",
        "How to check battery level?",
        "Keyboard not detected in wireless mode",
        "LED not working — software fix",
    ],
    "Artemis": [
        "How to swap switches?",
        "Backlight not working",
        "Software not detecting keyboard",
        "Windows key locked — how to unlock?",
        "LED stopped working after software update",
    ],
    "Firefly TKL": [
        "How to swap switches?",
        "How to adjust keyboard height?",
        "Backlight not working",
        "Software setup",
        "Windows key locked — how to unlock?",
    ],
    "Trinity": [
        "How to connect via Bluetooth?",
        "How to pair 2.4G dongle?",
        "Software not working in wireless mode",
        "Can I use Outemu switches to replace?",
        "How to check battery level?",
    ],
    "Astra": [
        "How to pair Bluetooth?",
        "Can I use Cherry MX switches?",
        "Software not working in Bluetooth mode",
        "Battery LED blinking red — what to do?",
        "How to switch between Windows and Mac mode?",
    ],
    "CryoCore": [
        "Headset not detected on PC",
        "Mic not working",
        "How does 7.1 surround work?",
        "How do I mute the mic?",
        "Warranty claim process",
    ],
    "Proteus": [
        "USB vs 3.5mm — which should I use?",
        "Mic not working",
        "RGB lighting control",
        "On-cable controller buttons",
        "Volume dial not working",
    ],
    "Immortal": [
        "How do I switch between modes?",
        "Bluetooth pairing steps",
        "Mic not working",
        "Battery life and charging",
        "Using on PS5 / Xbox",
    ],
    "CosmoBuds X220": [
        "How do I pair to my phone?",
        "How do I activate GOD Mode (low-latency)?",
        "Battery life and charging time",
        "One earbud not working",
        "Reset and re-pair earbuds",
    ],
    "Cyclone RGB": [
        "How do I control fan speed?",
        "Change RGB lighting effects",
        "Which laptop sizes are supported?",
        "USB hub ports not working",
        "Adjusting height / angle",
    ],
    "Dragonfly": [
        "How do I change RGB lighting?",
        "Software download for customisation",
        "Mouse DPI adjustment",
        "Phone holder and hotkeys",
        "Keyboard not detected",
    ],
}






# ── SESSION STATE ──
if "messages" not in st.session_state:
    st.session_state.messages = []


# ── COMPACT CATALOGUE for recommendation/comparison queries ──
# Sent when a customer asks "which should I buy?" with no specific product.
# ~2K tokens — far cheaper than the full 27K concatenated KB.





CATALOGUE_ALL = CATALOGUE_CONTROLLERS + CATALOGUE_MICE + CATALOGUE_KEYBOARDS + CATALOGUE_HEADSETS + CATALOGUE_ACCESSORIES




if "selected_product" not in st.session_state:
    _params = st.query_params
    # Support both ?page_title=... (new plugin — raw WooCommerce title)
    # and ?product=... (direct/legacy embed) for backwards compatibility
    _page_title = _params.get("page_title", "")
    _url_product = _params.get("product", "")
    if _page_title:
        st.session_state.selected_product = match_product_from_title(_page_title)
    elif _url_product and _url_product in PRODUCTS:
        st.session_state.selected_product = _url_product
    else:
        st.session_state.selected_product = "All Products"
if "embed_mode" not in st.session_state:
    _params = st.query_params
    st.session_state.embed_mode = _params.get("embed", "false").lower() == "true"
if "input_key" not in st.session_state:
    st.session_state.input_key = 0
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())[:8]
if "row_nums" not in st.session_state:
    st.session_state.row_nums = []
if "feedback_given" not in st.session_state:
    st.session_state.feedback_given = {}
if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False
if "show_admin" not in st.session_state:
    # v2.37.0: the admin panel is no longer exposed by a visible button.
    # It opens only when the URL carries ?admin  (e.g. ai.thecosmicbyte.com/?admin).
    # If ADMIN_URL_KEY is set in the environment, the value must match
    # (?admin=THEKEY) for a little extra obscurity; the OTP login still
    # gates actual access either way.
    _params = st.query_params
    # v2.37.1: a bare "?admin" (no =value) parses as an EMPTY string, which is
    # falsy — so trigger on the KEY being present, not on its value being truthy.
    _admin_present = "admin" in _params
    _admin_q = _params.get("admin", "")
    _admin_url_key = get_secret("ADMIN_URL_KEY", "")
    if _admin_url_key:
        st.session_state.show_admin = (_admin_q == _admin_url_key)
    else:
        st.session_state.show_admin = _admin_present

# ── AUTO DAILY DIGEST ──
auto_daily_digest()

# ── ADMIN PAGE ──
ADMIN_PASSWORD = get_secret("ADMIN_PASSWORD", "cosmicbyte_admin")

# ── ADMIN EMAIL + OTP LOGIN (v2.32.0, Brevo delivery v2.33.0) ──────────
# Replaces the single shared-password admin login with email + one-time
# code (OTP), delivered via Brevo (the transactional email service already
# used by the website + pickup portal), with automatic Gmail SMTP fallback.
# Includes rate limiting (per-email + global) to deter spam/bots, a verify-
# attempt cap to stop brute-forcing the 6-digit code, and email-enumeration
# resistance (the form behaves identically for whitelisted and non-
# whitelisted emails).
#
# New env vars:
#   ADMIN_EMAILS                  -- comma-separated whitelist of emails
#                                    allowed to request an admin OTP.
#                                    Defaults to
#                                    ronak.gupta@thecosmicbyte.com if
#                                    unset. Add more (comma-separated) to
#                                    authorise additional admins.
#   ADMIN_ALLOW_PASSWORD_FALLBACK -- "true" re-enables the old shared-
#                                    password login as an emergency
#                                    break-glass (default OFF). Use only
#                                    if email delivery breaks; disable
#                                    again afterwards.
#
# ADMIN_PASSWORD is still used as the HMAC key for the session cookie and
# for hashing OTPs at rest, so the existing 8h cookie-persistence keeps
# working unchanged.
ADMIN_OTP_LENGTH = 6
ADMIN_OTP_TTL_MINUTES = 10
ADMIN_OTP_MAX_VERIFY_ATTEMPTS = 5       # wrong-code tries before the code is burned
ADMIN_OTP_MAX_SENDS_PER_EMAIL = 3       # OTP requests per email...
ADMIN_OTP_SEND_WINDOW_MINUTES = 15      # ...within this rolling window
ADMIN_OTP_GLOBAL_MAX_SENDS = 20         # total OTP sends across all emails...
ADMIN_OTP_GLOBAL_WINDOW_MINUTES = 60    # ...within this rolling window (defence in depth)

ADMIN_OTP_STATE_PATH = (
    os.path.join(PERSISTENT_DATA_DIR, "admin_otp_state.json")
    if (PERSISTENT_DATA_DIR and os.path.isdir(PERSISTENT_DATA_DIR))
    else None
)

def _admin_allowed_emails():
    """Whitelist of emails permitted to request an admin OTP.
    Comma-separated env var ADMIN_EMAILS; falls back to the operator's
    admin address so the panel works out-of-the-box without env setup."""
    raw = get_secret("ADMIN_EMAILS", "ronak.gupta@thecosmicbyte.com")
    return {e.strip().lower() for e in raw.split(",") if e.strip()}

@st.cache_resource
def _otp_memory_store():
    """In-memory OTP/rate-limit store, used only when no persistent disk is
    mounted. Shared across all sessions on this instance; lost on restart
    (acceptable — OTPs are short-lived and rate-limit windows are short)."""
    return {"_data": {}}

def _load_otp_state():
    if ADMIN_OTP_STATE_PATH is None:
        return dict(_otp_memory_store()["_data"])
    if not os.path.exists(ADMIN_OTP_STATE_PATH):
        return {}
    try:
        with _log_disk_lock:
            with open(ADMIN_OTP_STATE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        print(f"[support_portal_v2] WARNING: otp state read failed: {e}", flush=True)
        return {}

def _save_otp_state(state):
    if ADMIN_OTP_STATE_PATH is None:
        _otp_memory_store()["_data"] = dict(state)
        return
    try:
        tmp_path = ADMIN_OTP_STATE_PATH + ".tmp"
        with _log_disk_lock:
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(state, f)
            os.replace(tmp_path, ADMIN_OTP_STATE_PATH)
    except Exception as e:
        print(f"[support_portal_v2] WARNING: otp state save failed: {e}", flush=True)

def _prune_otp_state(state):
    """Drop expired per-email entries and out-of-window send timestamps so
    the state file stays small and rate-limit windows roll correctly."""
    now = datetime.now()
    send_cutoff = now - timedelta(minutes=ADMIN_OTP_SEND_WINDOW_MINUTES)
    for email in list(state.keys()):
        if email == "_global_sends":
            continue
        ent = state.get(email) or {}
        kept = []
        for s in ent.get("sends", []):
            try:
                if datetime.fromisoformat(s) > send_cutoff:
                    kept.append(s)
            except Exception:
                pass
        ent["sends"] = kept
        exp = ent.get("expires")
        try:
            otp_expired = (not exp) or datetime.fromisoformat(exp) < now
        except Exception:
            otp_expired = True
        if otp_expired and not kept:
            del state[email]
        else:
            state[email] = ent
    g_cutoff = now - timedelta(minutes=ADMIN_OTP_GLOBAL_WINDOW_MINUTES)
    gkept = []
    for s in state.get("_global_sends", []):
        try:
            if datetime.fromisoformat(s) > g_cutoff:
                gkept.append(s)
        except Exception:
            pass
    state["_global_sends"] = gkept
    return state

def _otp_send_allowed(email, state):
    """Return (allowed: bool, message: str). Enforces per-email and global
    send rate limits."""
    now = datetime.now()
    ent = state.get(email, {})
    sends = ent.get("sends", [])
    if len(sends) >= ADMIN_OTP_MAX_SENDS_PER_EMAIL:
        try:
            oldest = min(datetime.fromisoformat(s) for s in sends)
            wait = int((oldest + timedelta(minutes=ADMIN_OTP_SEND_WINDOW_MINUTES) - now).total_seconds() // 60) + 1
        except Exception:
            wait = ADMIN_OTP_SEND_WINDOW_MINUTES
        return False, f"Too many code requests for this email. Please wait about {max(wait,1)} minute(s) and try again."
    if len(state.get("_global_sends", [])) >= ADMIN_OTP_GLOBAL_MAX_SENDS:
        return False, "The login system is temporarily busy. Please try again in a few minutes."
    return True, ""

def _generate_otp():
    return "".join(secrets.choice("0123456789") for _ in range(ADMIN_OTP_LENGTH))

def _hash_otp(otp, email):
    """HMAC the OTP keyed by ADMIN_PASSWORD + email, so the stored value is
    useless to an attacker even if the state file leaks."""
    return hmac.new(
        ADMIN_PASSWORD.encode(),
        f"{email.lower()}:{otp}".encode(),
        hashlib.sha256,
    ).hexdigest()

def send_otp_email(recipient, otp):
    """Send a one-time admin login code.

    Prefers Brevo — the transactional email service already used by the
    Cosmic Byte website and the Reverse Pickup portal — via its HTTP API
    (same pattern as the pickup portal's send_login_code). Falls back to
    the existing Gmail SMTP path if BREVO_API_KEY isn't configured or the
    Brevo call fails, so OTP delivery keeps working either way.

    Brevo env vars (same names as the pickup portal, so the values can be
    reused):
      BREVO_API_KEY    -- the Brevo API key (if unset, falls back to Gmail)
      BREVO_URL        -- endpoint (default https://api.brevo.com/v3/smtp/email)
      EMAIL_FROM       -- verified sender (default no-reply@thecosmicbyte.com)
      EMAIL_FROM_NAME  -- sender display name (default "Cosmic Byte Support")
    """
    subject = "Your Cosmic Byte admin login code"
    text_body = (
        f"Your Cosmic Byte admin login code is: {otp}\n\n"
        f"This code expires in {ADMIN_OTP_TTL_MINUTES} minutes and can be used once.\n"
        f"If you didn't request this, you can safely ignore this email.\n\n"
        f"- Cosmic Byte Support"
    )

    # ---- Preferred path: Brevo transactional email API ----
    brevo_key = get_secret("BREVO_API_KEY")
    if brevo_key:
        try:
            brevo_url = get_secret("BREVO_URL", "https://api.brevo.com/v3/smtp/email")
            from_email = get_secret("EMAIL_FROM", "no-reply@thecosmicbyte.com")
            from_name = get_secret("EMAIL_FROM_NAME", "Cosmic Byte Support")
            html = (
                "<div style='font-family:Arial,Helvetica,sans-serif;max-width:480px;margin:auto'>"
                "<p>Your Cosmic Byte admin login code is:</p>"
                f"<p style='font-size:32px;font-weight:700;letter-spacing:6px;margin:16px 0'>{otp}</p>"
                f"<p>This code expires in {ADMIN_OTP_TTL_MINUTES} minutes and can be used once.</p>"
                "<p style='color:#888;font-size:13px'>If you didn't request this, you can safely ignore this email.</p>"
                "<p style='color:#888;font-size:13px'>— Cosmic Byte Support</p>"
                "</div>"
            )
            r = requests.post(
                brevo_url,
                headers={"api-key": brevo_key,
                         "content-type": "application/json",
                         "accept": "application/json"},
                json={"sender": {"name": from_name, "email": from_email},
                      "to": [{"email": recipient}],
                      "subject": subject,
                      "htmlContent": html,
                      "textContent": text_body},
                timeout=20,
            )
            if r.status_code in (200, 201):
                return True
            print(f"[support_portal_v2] WARNING: Brevo OTP send failed "
                  f"({r.status_code}: {r.text[:200]}); trying Gmail fallback", flush=True)
            # fall through to Gmail fallback
        except Exception as e:
            print(f"[support_portal_v2] WARNING: Brevo OTP send error: {e}; trying Gmail fallback", flush=True)
            # fall through to Gmail fallback

    # ---- Fallback path: Gmail SMTP (existing path the daily digest uses) ----
    try:
        gmail_user = get_secret("GMAIL_SENDER")
        gmail_app_pw = get_secret("GMAIL_APP_PASSWORD")
        if not gmail_user or not gmail_app_pw:
            print("[support_portal_v2] WARNING: OTP not sent — no Brevo key and no Gmail secrets", flush=True)
            return False
        msg = MIMEText(text_body)
        msg["From"] = gmail_user
        msg["To"] = recipient
        msg["Subject"] = subject
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(gmail_user, gmail_app_pw)
            server.sendmail(gmail_user, recipient, msg.as_string())
        return True
    except Exception as e:
        print(f"[support_portal_v2] WARNING: OTP email send failed (Gmail fallback): {e}", flush=True)
        return False


# ── ADMIN OTP — SMS + WHATSAPP CHANNELS (v2.37.0) ─────────────────────
# Mirrors the Cosmic Byte WooCommerce OTP plugin so the SAME credentials
# can be reused — just set them in the Render environment:
#   WhatsApp via LimeChat CVF-events API (fires the approved
#   "cosmicbyte_otp" WhatsApp template):
#     LIMECHAT_AUTH_VALUE        -- the x-limechat-uat token (REQUIRED)
#     LIMECHAT_URL               -- default https://flow-builder.limechat.ai/api/v1/cvf-events
#     LIMECHAT_AUTH_HEADER_NAME  -- default x-limechat-uat
#     LIMECHAT_FB_ACCOUNT_ID     -- optional x-fb-account-id header value
#     LIMECHAT_EVENT_NAME        -- default cosmicbyte_otp
#   SMS via a URL-template bulk gateway (Indian-gateway pattern):
#     SMS_TPL_URL                -- full URL with ##phone## ##otp## ##message## (REQUIRED)
#     SMS_TPL_METHOD             -- GET (default) or POST
#     SMS_TPL_SUCCESS_MATCH      -- optional substring that must appear in a success body
#     SMS_TPL_STRIP_PLUS         -- "yes" (default) sends digits without the leading +
#   ADMIN_PHONES                 -- comma-separated whitelist of admin mobile numbers
def _normalize_phone_for_otp(raw, default_cc="91"):
    """Return (e164, digits_only, without_country_code). A bare 10-digit
    number gets the default country code (91 = India) prepended, matching
    the website plugin's behaviour."""
    digits = re.sub(r"\D", "", raw or "")
    if not digits:
        return "", "", ""
    if len(digits) == 10:
        digits = default_cc + digits
    without_cc = digits[len(default_cc):] if (digits.startswith(default_cc) and len(digits) > 10) else digits
    return "+" + digits, digits, without_cc

def _admin_allowed_phones():
    """Comma-separated env ADMIN_PHONES, normalised to digits-only for matching.
    Empty by default — the operator sets their admin mobile number in Render."""
    raw = get_secret("ADMIN_PHONES", "")
    out = set()
    for p in (raw or "").split(","):
        _, digits, _ = _normalize_phone_for_otp(p.strip())
        if digits:
            out.add(digits)
    return out

def send_otp_whatsapp(phone_raw, otp):
    """WhatsApp OTP via LimeChat CVF-events. Returns (success, reason)."""
    auth_value = get_secret("LIMECHAT_AUTH_VALUE")
    if not auth_value:
        print("[support_portal_v2] WARNING: WhatsApp OTP not sent — LIMECHAT_AUTH_VALUE unset", flush=True)
        return False, "LIMECHAT_AUTH_VALUE is not set in the Render environment."
    url = get_secret("LIMECHAT_URL", "https://flow-builder.limechat.ai/api/v1/cvf-events")
    header_name = get_secret("LIMECHAT_AUTH_HEADER_NAME", "x-limechat-uat")
    fb_account_id = get_secret("LIMECHAT_FB_ACCOUNT_ID", "")
    event_name = get_secret("LIMECHAT_EVENT_NAME", "cosmicbyte_otp")
    e164, digits, without_cc = _normalize_phone_for_otp(phone_raw)
    headers = {"Content-Type": "application/json", header_name: auth_value}
    if fb_account_id:
        headers["x-fb-account-id"] = fb_account_id
    body = {"distinct_id": digits, "phone": e164, "event": event_name,
            "data": {"otp": otp, "phone_number": without_cc}}
    try:
        r = requests.post(url, headers=headers, json=body, timeout=15)
        if r.status_code in (200, 201, 202):
            return True, ""
        reason = f"LimeChat returned HTTP {r.status_code}: {(r.text or '')[:160]}"
        print(f"[support_portal_v2] WARNING: WhatsApp OTP send failed ({reason})", flush=True)
        return False, reason
    except Exception as e:
        print(f"[support_portal_v2] WARNING: WhatsApp OTP send error: {e}", flush=True)
        return False, f"connection error reaching LimeChat: {e}"

def send_otp_sms(phone_raw, otp, message):
    """SMS OTP via a configurable URL-template gateway. Returns (success, reason).
    The URL template embeds the gateway user/password/sender and uses the
    placeholders ##phone## ##otp## ##message## (each URL-encoded on substitution)."""
    from urllib.parse import quote, urlparse, parse_qs
    url_template = get_secret("SMS_TPL_URL", "")
    if not url_template:
        print("[support_portal_v2] WARNING: SMS OTP not sent — SMS_TPL_URL unset", flush=True)
        return False, "SMS_TPL_URL is not set in the Render environment."
    method = (get_secret("SMS_TPL_METHOD", "GET") or "GET").upper()
    if method not in ("GET", "POST"):
        method = "GET"
    success_pat = get_secret("SMS_TPL_SUCCESS_MATCH", "")
    strip_plus = (get_secret("SMS_TPL_STRIP_PLUS", "yes") or "yes").lower() == "yes"
    e164, digits, _ = _normalize_phone_for_otp(phone_raw)
    phone_for_send = digits if strip_plus else e164
    subs = {"##phone##": quote(phone_for_send), "##message##": quote(message), "##otp##": quote(otp)}
    final = url_template
    for k, v in subs.items():
        final = final.replace(k, v)
    try:
        if method == "POST":
            parsed = urlparse(final)
            base = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
            form = {k: v[0] for k, v in parse_qs(parsed.query).items()}
            r = requests.post(base, data=form, timeout=15)
        else:
            r = requests.get(final, timeout=15)
        ok = 200 <= r.status_code < 300
        if ok and success_pat and success_pat.lower() not in (r.text or "").lower():
            reason = (f"gateway returned HTTP {r.status_code} but the body did not contain "
                      f"the success marker '{success_pat}': {(r.text or '')[:120]}")
            print(f"[support_portal_v2] WARNING: SMS OTP send failed ({reason})", flush=True)
            return False, reason
        if ok:
            return True, ""
        reason = f"SMS gateway returned HTTP {r.status_code}: {(r.text or '')[:160]}"
        print(f"[support_portal_v2] WARNING: SMS OTP send failed ({reason})", flush=True)
        return False, reason
    except Exception as e:
        print(f"[support_portal_v2] WARNING: SMS OTP send error: {e}", flush=True)
        return False, f"connection error reaching the SMS gateway: {e}"

def send_otp_via_channel(channel, identifier, otp):
    """Dispatch an OTP to the chosen channel. Returns (success, reason).
    Email keeps the existing Brevo/Gmail path untouched."""
    if channel == "WhatsApp":
        return send_otp_whatsapp(identifier, otp)
    if channel == "SMS":
        msg = (f"Your Cosmic Byte admin login code is {otp}. "
               f"Valid for {ADMIN_OTP_TTL_MINUTES} minutes.")
        return send_otp_sms(identifier, otp, msg)
    ok = send_otp_email(identifier, otp)
    return ok, ("" if ok else "the email backend isn't delivering (check Brevo/Gmail env + logs)")

def _admin_phone_for_email(email):
    """Resolve the admin phone (digits-only) paired with an email.
    Looks in ADMIN_CONTACTS ("email:phone, email2:phone2"); if no explicit
    pairing, falls back to the first ADMIN_PHONES entry (single-admin case)."""
    raw = get_secret("ADMIN_CONTACTS", "")
    for pair in (raw or "").split(","):
        if ":" in pair:
            e, p = pair.split(":", 1)
            if e.strip().lower() == (email or "").strip().lower():
                _, digits, _ = _normalize_phone_for_otp(p.strip())
                return digits
    phones = sorted(_admin_allowed_phones())
    return phones[0] if phones else ""

def send_otp_multi(channels, email, phone, otp):
    """Send the SAME otp across several channels. Returns (any_success, results)
    where results maps channel -> (ok, reason). Email is the guaranteed path;
    WhatsApp/SMS are skipped (not failed hard) if no admin phone is configured."""
    results = {}
    for ch in channels:
        if ch == "Email":
            ok = send_otp_email(email, otp)
            results["Email"] = (ok, "" if ok else "email backend not delivering")
        elif ch in ("WhatsApp", "SMS"):
            if not phone:
                results[ch] = (False, "no admin phone configured (set ADMIN_PHONES / ADMIN_CONTACTS)")
                continue
            if ch == "WhatsApp":
                results[ch] = send_otp_whatsapp(phone, otp)
            else:
                msg = (f"Your Cosmic Byte admin login code is {otp}. "
                       f"Valid for {ADMIN_OTP_TTL_MINUTES} minutes.")
                results[ch] = send_otp_sms(phone, otp, msg)
    any_ok = any(v[0] for v in results.values())
    return any_ok, results



# ── ADMIN HIERARCHICAL GROUPING (v2.21.0) ──
# With disk persistence (v2.17.0+), the admin conversation log grows
# indefinitely. The flat list became unworkable past a few days. The
# helpers below bucket rows into Month -> Week -> Day -> conversation
# so the admin can collapse old months and drill into specific days.
def _group_log_for_admin(rows_with_idx):
    """Group (filtered_idx, row) pairs into a sorted Month -> Week -> Day
    hierarchy for the admin dashboard.

    Input:
        rows_with_idx: list of (idx, row_dict). The idx is preserved as-is
        so per-row Streamlit widget keys (photo download buttons etc.) stay
        stable when called from the grouped renderer.

    Output: a list of month dicts, each:
        {
          'month_label': 'May 2026',
          'month_count': total rows in this month,
          'weeks': [
            {
              'week_label': 'Week of 04 May',
              'week_count': total rows in this week,
              'days': [
                {
                  'day_label': '08 May 2026 (Fri)',
                  'day_count': total rows on this day,
                  'rows': [(idx, row), ...],   # sorted by Time desc
                },
                ...   # most-recent day first
              ],
            },
            ...   # most-recent week first
          ],
        },
        ...   # most-recent month first

    Rows whose Date can't be parsed (corrupt log entry, format drift) are
    bucketed into a synthetic '(Undated)' group at the bottom rather than
    dropped, so the admin still sees them."""
    from collections import defaultdict

    by_day = defaultdict(list)  # date_obj or None -> [(idx, row)]
    for idx, r in rows_with_idx:
        date_str = r.get("Date", "")
        try:
            d = datetime.strptime(date_str, "%d %b %Y").date()
        except (ValueError, TypeError):
            d = None
        by_day[d].append((idx, r))

    # Sort each day's rows by Time desc (lex sort works for "HH:MM")
    for d in by_day:
        by_day[d].sort(key=lambda ir: ir[1].get("Time", ""), reverse=True)

    # Group days into (month, week)
    grouped = defaultdict(lambda: defaultdict(list))
    # ^ {(year, month): {week_start_date: [(day_date, items), ...]}}
    undated_items = []
    for d, items in by_day.items():
        if d is None:
            undated_items.extend(items)
            continue
        month_key = (d.year, d.month)
        week_start = d - timedelta(days=d.weekday())  # Monday-of-the-week
        grouped[month_key][week_start].append((d, items))

    result = []
    for month_key in sorted(grouped.keys(), reverse=True):
        year, month_num = month_key
        month_label = datetime(year, month_num, 1).strftime("%B %Y")
        weeks = grouped[month_key]
        week_data = []
        month_count = 0
        for week_start in sorted(weeks.keys(), reverse=True):
            week_label = f"Week of {week_start.strftime('%d %b')}"
            day_entries = sorted(weeks[week_start], key=lambda x: x[0], reverse=True)
            day_data = []
            week_count = 0
            for d, items in day_entries:
                day_label = d.strftime("%d %b %Y (%a)")
                day_data.append({
                    'day_label': day_label,
                    'day_count': len(items),
                    'rows': items,
                })
                week_count += len(items)
            week_data.append({
                'week_label': week_label,
                'week_count': week_count,
                'days': day_data,
            })
            month_count += week_count
        result.append({
            'month_label': month_label,
            'month_count': month_count,
            'weeks': week_data,
        })

    if undated_items:
        result.append({
            'month_label': '(Undated)',
            'month_count': len(undated_items),
            'weeks': [{
                'week_label': '(Undated)',
                'week_count': len(undated_items),
                'days': [{
                    'day_label': '(Undated)',
                    'day_count': len(undated_items),
                    'rows': undated_items,
                }],
            }],
        })

    return result


def _score_conversation_risk(customer_msg, ai_response):
    """Score a conversation pair for review-risk based on heuristics
    derived from real fabrications observed in the cb_kb.py changelog
    (2026-05-09: v1.4.1 Eclipse calibration, v1.5.1 Ares Pro back label,
    v1.5.2 warranty advocacy, v1.6.2 Ares dongle, v1.7.0 Ares XInput,
    plus Rule #14 violations across the board).

    Returns a dict:
      {'score': int, 'flags': [(label, points), ...]}

    The score is a sum of points from each heuristic that fires.
    Higher score = more likely to need operator review. Heuristic
    points are tuned against today's known fabrications -- the goal
    is for every confirmed-bad response in today's logs to score >= 3
    (yellow or higher), and for typical correct responses to score 0.

    Display thresholds (handled by the caller):
        0       -> no badge
        1-2     -> yellow (low risk, possibly worth a glance)
        3-4     -> orange (medium, likely worth review)
        5+      -> red (high, almost certainly review-worthy)

    All heuristics are pure regex / substring matching, no LLM calls.
    The function is idempotent and side-effect-free; safe to call at
    every row render.
    """
    flags = []
    customer_text = (customer_msg or "").strip()
    customer_lower = customer_text.lower()
    response_text = ai_response or ""
    response_lower = response_text.lower()
    customer_words = customer_lower.split()

    # H1: Button-combo with timing -- "Hold X + Y for N seconds" pattern.
    # Almost every fabricated procedure today included this shape (Eclipse
    # Turbo+Y, Ares Turbo+Back / Turbo+Home, etc.). Note that legitimate
    # Cosmic Byte procedures DO have these patterns too, so this is
    # informational rather than damning -- but worth a glance.
    if re.search(r"hold\s+\w+\s*\+\s*\w+(?:\s+\w+)?\s*(?:button(?:s)?)?\s*(?:together)?\s*for\s+\d+\s+second", response_lower):
        flags.append(("Button combo with timing", 2))

    # H2: LED color claim with high specificity. The Ares Pro fabrication
    # was "Orange LED = XInput" -- there is no orange LED on Ares Pro.
    # Catches both the "X LED = ..." form and "LED will turn X" form.
    if re.search(r"\b(orange|yellow|red|green|blue|white|purple|pink)\s+led\s*(?:[=:]|\bmeans\b|\bindicates\b)", response_lower) or \
       re.search(r"led\s+(?:will\s+)?(?:turn|be|become|change\s+to|light\s+up)\s+(?:solid\s+)?(orange|yellow|red|green|blue|white|purple|pink)", response_lower):
        flags.append(("LED color claim", 1))

    # H3: Vague question + multi-step response (Rule #14 violation pattern).
    # This is the highest-value heuristic -- catches the "AI generated a
    # procedure for an ambiguous question" failure mode.
    if 1 <= len(customer_words) <= 4 and len(customer_text) >= 2:
        # Count numbered list items at start of lines (markdown 1. 2. 3.)
        numbered_items = len(re.findall(r"^\s*\d+\.\s+\S", response_text, re.MULTILINE))
        if numbered_items >= 3:
            flags.append(("Short question + multi-step procedure", 3))

    # H4: Warranty advocacy patterns (the Hades headset case from v1.5.2).
    # The AI was drafting claim emails, assigning severity ratings, and
    # coaching customers on how to argue against rejection grounds.
    advocacy_patterns = [
        (r"\bsubject\s*:\s*\*?\*?warranty\s+claim", "Drafted email subject"),
        (r"\b(this|these|all\s+three).{0,40}strengthens?\s+your\s+claim", "Coaching language"),
        (r"\bmuch\s+harder\s+to\s+argue", "Coaching against rejection"),
        (r"\bpattern\s+of\s+(?:poor\s+)?manufacturing\s+(?:quality|defects?)", "Case-strength framing"),
        (r"\binadequate\s+solder\s+joint", "Fabricated root cause"),
        (r"\bloose\s+internal\s+component", "Fabricated root cause"),
        (r"\bcapacitor\s+failure", "Fabricated root cause"),
    ]
    for pattern, label in advocacy_patterns:
        if re.search(pattern, response_lower):
            flags.append((f"Warranty advocacy: {label}", 3))
            break  # one advocacy flag is enough; don't double-count

    # H5: Categorical warranty pre-judgment (Rule #11/12 violation).
    # The AI is supposed to be neutral on warranty outcomes -- only the
    # support team can determine coverage. Flag responses that pre-judge.
    cat_patterns = [
        r"\byou(?:'ll|\s+will)\s+(?:definitely\s+)?be\s+covered",
        r"\bthis\s+(?:is|qualifies)\s+(?:for|as)\s+(?:a\s+)?(?:warranty|replacement|covered)",
        r"\bdefinitely\s+(?:a\s+)?manufacturing\s+defect",
        r"\bclear\s+manufacturing\s+defect",
        r"\bthey(?:'ll|\s+will)\s+have\s+to\s+honour",
    ]
    for pattern in cat_patterns:
        if re.search(pattern, response_lower):
            # Reduce risk if the response also includes neutral framing nearby
            if "support team will evaluate" in response_lower or "support team will look" in response_lower:
                flags.append(("Coverage pre-judgment (with hedge)", 1))
            else:
                flags.append(("Coverage pre-judgment", 3))
            break

    # H6: Severity rating language (advocacy-flavoured)
    if re.search(r"\bseverity\s*[:*]+\s*\*?\*?\s*(high|medium|low|critical|severe|moderate)", response_lower):
        flags.append(("Severity rating assigned", 2))

    # H7: Drafted email template (Subject + Body shape inside the response)
    if "subject:" in response_lower and ("body:" in response_lower or "dear " in response_lower):
        flags.append(("Drafted email template", 3))

    # H8: Specific fabrication phrases we already caught today. This is
    # an "exact-match safety net" -- if any of these reappear despite the
    # anti-hallucination guards in cb_kb.py, that's a regression worth
    # surfacing immediately. Update this list as new fabrications get
    # caught and added to per-product anti-hallucination guards.
    known_fabrications = [
        ("turbo + y for 3 seconds",     "Eclipse: TURBO + Y combo"),
        ("turbo + back for 3 seconds",  "Ares: TURBO + Back combo"),
        ("turbo + home for 3 seconds",  "Ares: TURBO + Home combo"),
        ("y + home for 3 seconds",      "Lumora: Y + HOME (should be Y + P)"),
    ]
    for phrase, label in known_fabrications:
        if phrase in response_lower:
            flags.append((f"Known fabrication: {label}", 4))

    # H9: Customer-stated framing inconsistent with detected product.
    # Cheap approximation: if the response itself acknowledges the
    # customer's connection mode but the product detection in the row
    # would suggest a mismatch. We don't have product detection in
    # scope here, so we use a simpler proxy: response contains both a
    # connection-mode word AND mentions of multiple Ares variants.
    # This catches the Ares Wireless + "wired USB cable" case from v1.7.0.
    if "ares wireless" in response_lower and ("wired usb" in response_lower or "via wired" in response_lower):
        flags.append(("Possible product-mode mismatch (Ares Wireless + wired)", 2))

    score = sum(points for _, points in flags)
    return {"score": score, "flags": flags}


def _risk_badge(score):
    """Return a single-emoji badge for a risk score, suitable for inclusion
    in a row label. Returns empty string for score 0 (no clutter on
    clean rows).
    """
    if score == 0:
        return ""
    if score <= 2:
        return "🟡"
    if score <= 4:
        return "🟠"
    return "🔴"


def _render_paginated_rows(rows_with_idx, page_key, page_size):
    """Render a list of (filtered_idx, row_dict) tuples with Prev / Next
    pagination controls.

    v2.24.6: introduced to keep the admin dashboard scroll length bounded
    on days with many conversations. Without pagination, a day with 56
    conversations + several expanded rows produces an unwieldy infinite
    scroll. With pagination set to 10 per page, the worst-case scroll
    length is ~10 conversations regardless of the day's total volume.

    Parameters:
        rows_with_idx : list of (filtered_idx, row_dict)
            The rows to display. The filtered_idx is preserved so per-row
            widget keys (photo download buttons etc.) stay stable.
        page_key : str
            Unique key under which the current page is tracked in
            st.session_state. Use one key per logical pagination context
            (e.g. one per day_label, one for the flat-view list).
        page_size : int
            How many rows per page. The Prev/Next UI is suppressed when
            the total row count is <= page_size, so small days still
            render as a single uninterrupted list.

    Behaviour:
        - Pagination state survives reruns within a session, so opening
          a row does not reset the user back to page 1.
        - If page_size shrinks (user changed selector from 50 -> 10) and
          the previously stored page is now out of bounds, the page is
          clamped back to 0 silently.
        - The "Reset pages" button at the top of the dashboard clears
          every key with the `_admin_page__` prefix in one go, jumping
          all days back to page 1 simultaneously.
    """
    total = len(rows_with_idx)
    if total <= page_size:
        # Single page -- no pagination UI needed, render everything.
        for i, r in rows_with_idx:
            _render_admin_conversation_row(i, r)
        return

    total_pages = (total + page_size - 1) // page_size
    current_page = st.session_state.get(page_key, 0)
    # Clamp in case page_size shrank since the page was last set.
    if current_page < 0 or current_page >= total_pages:
        current_page = 0
        st.session_state[page_key] = 0

    start = current_page * page_size
    end = min(start + page_size, total)

    # Pagination header: Prev | "Page [N] of Y · showing A-B of N" | Next
    # v2.27.1: HOT-FIX. The v2.26.0 implementation tried to keep the
    # number_input's displayed value in sync with the actual page state
    # by manually writing st.session_state[jump_widget_key] = new_page+1
    # inside the Prev/Next button click handlers. Streamlit raises
    # StreamlitAPIException for this -- once a widget has been
    # instantiated (in any prior run), its session_state key cannot be
    # modified externally, even after st.rerun(). The previous approach
    # broke Prev/Next entirely on production.
    #
    # The fix: use a DYNAMIC widget key that includes the current page
    # number (f"...__jump_at_p{current_page}"). When current_page changes
    # via Prev/Next click + st.rerun(), the widget gets a brand-new key
    # that has no prior session_state, so Streamlit honours the
    # value=current_page+1 parameter on first instantiation. No manual
    # session_state manipulation needed -- the widget re-renders with
    # the correct value automatically because it's effectively a "new"
    # widget at the new page. Cost: old widget keys accumulate in
    # session_state as the operator paginates, but page changes within
    # a session are bounded (max ~few dozen) so this is harmless.
    p1, p2_input, p2_label, p3 = st.columns([1, 0.7, 2.3, 1])
    jump_widget_key = f"{page_key}__jump_at_p{current_page}"
    with p1:
        prev_disabled = (current_page == 0)
        if st.button(
            "← Previous",
            key=f"{page_key}__prev",
            disabled=prev_disabled,
            use_container_width=True,
        ):
            st.session_state[page_key] = current_page - 1
            st.rerun()
    with p2_input:
        # Number-input for direct page jumps. Streamlit's number_input
        # commits on blur or Enter; the value change triggers a rerun
        # and we read the new value below to update page state.
        new_page_1based = st.number_input(
            "Page",
            min_value=1,
            max_value=total_pages,
            value=current_page + 1,
            step=1,
            key=jump_widget_key,
            label_visibility="collapsed",
        )
        if int(new_page_1based) - 1 != current_page:
            st.session_state[page_key] = int(new_page_1based) - 1
            st.rerun()
    with p2_label:
        st.markdown(
            f"<div style='text-align:center; padding-top:6px; opacity:0.85'>"
            f"of <b>{total_pages}</b> · "
            f"showing {start + 1}–{end} of {total}"
            f"</div>",
            unsafe_allow_html=True,
        )
    with p3:
        next_disabled = (current_page + 1 >= total_pages)
        if st.button(
            "Next →",
            key=f"{page_key}__next",
            disabled=next_disabled,
            use_container_width=True,
        ):
            st.session_state[page_key] = current_page + 1
            st.rerun()

    # Render only the rows for this page.
    page_rows = rows_with_idx[start:end]
    for i, r in page_rows:
        _render_admin_conversation_row(i, r)


def _render_admin_conversation_row(i, r):
    """Render one conversation row's expander (customer msg, photos, AI
    response, feedback). Factored out of render_admin in v2.21.0 so both
    the flat path and the grouped Month/Week/Day path can share the same
    UI without duplication. `i` is the per-row index used for unique
    Streamlit widget keys (specifically the photo download buttons).

    History note (v2.24.4 -> v2.24.5):
    v2.24.4 briefly replaced the per-row st.expander with a button +
    conditional-content accordion to enforce "only one row open at a
    time". That worked functionally but had two problems Ronak rejected:
      (a) the buttons inherited the app's orange brand colour, making
          every row look like a warning / call-to-action rather than a
          neutral expandable header.
      (b) rendering 173 st.button widgets + a full-page st.rerun() on
          every click was significantly slower than 173 native
          st.expander widgets.
    v2.24.5 reverts to st.expander. Multiple rows can be open at once
    again -- the trade-off Ronak preferred over the button approach.
    The "too-long page" concern from the original v2.24.4 ask will be
    addressed differently (likely via pagination / smarter day-collapse
    defaults) in a future bump."""
    try:
        customer_msg = r.get("Customer Message", "")
        ai_resp      = r.get("AI Response", "")
        # v2.22.0: include the Source ("web" or "discord") in the label so
        # Ronak can see channel mix at a glance when scrolling. Pre-v2.22 rows
        # default to "web" via .get(..., "web").
        source_tag = r.get("Source", "web") or "web"

        # v2.26.0: compute review-risk score for this conversation. Score
        # is derived from heuristics that match patterns observed in
        # actual production fabrications (see _score_conversation_risk
        # docstring). The badge appears at the START of the row label
        # so the operator can scan a long list and spot risky rows
        # without expanding each one.
        risk = _score_conversation_risk(customer_msg, ai_resp)
        badge = _risk_badge(risk["score"])
        badge_prefix = f"{badge} " if badge else ""

        label = (
            f"{badge_prefix}{r.get('Date','?')} {r.get('Time','?')} "
            f"· [{source_tag}] · {r.get('Product','?')} "
            f"· {customer_msg[:55]}{'…' if len(customer_msg) > 55 else ''}"
        )
        with st.expander(label):
            # v2.26.0: if the row was flagged for review, show a callout
            # at the top of the expanded content explaining which
            # heuristics matched. This gives the operator immediate
            # context for why the row caught the filter -- instead of
            # having to guess which part of the response was suspicious.
            if risk["score"] > 0:
                flag_lines = "\n".join(
                    f"  - {label_text} *(+{points} pts)*"
                    for label_text, points in risk["flags"]
                )
                st.warning(
                    f"🚩 **Flagged for review (risk score: {risk['score']})**\n\n"
                    f"{flag_lines}\n\n"
                    f"*These heuristics are pattern-matchers, not a verdict — "
                    f"please review the response below to decide whether the AI's "
                    f"reply was actually wrong, or whether it's a false positive.*"
                )
            st.caption(f"Session: {r.get('Session ID','?')}")
            st.markdown("**Customer message**")
            st.text(customer_msg)
            # If this row has thumbnails attached, render them in a 4-column grid.
            # Stored as a JSON list of {name, data} where data is a base64 JPEG.
            thumbs_raw = r.get("Image Thumbnails", "")
            if thumbs_raw:
                try:
                    thumbs = json.loads(thumbs_raw)
                    if thumbs:
                        st.markdown(f"**Attached photos ({len(thumbs)})**")
                        cols = st.columns(min(4, len(thumbs)))
                        for ti, t in enumerate(thumbs):
                            with cols[ti % len(cols)]:
                                try:
                                    thumb_bytes = base64.b64decode(t["data"])
                                    original_name = t.get("name", f"image_{ti+1}")
                                    # Thumbnails are stored as JPEG (we convert in
                                    # _make_thumbnails_for_log), so force .jpg on
                                    # download so the file opens cleanly regardless
                                    # of what the customer originally uploaded.
                                    base_name = os.path.splitext(original_name)[0] or f"image_{ti+1}"
                                    dl_filename = f"{base_name}.jpg"
                                    st.image(thumb_bytes, caption=original_name, width=180)
                                    st.download_button(
                                        label="📥 Download photo",
                                        data=thumb_bytes,
                                        file_name=dl_filename,
                                        mime="image/jpeg",
                                        key=f"dl_{i}_{ti}",
                                        use_container_width=True,
                                    )
                                except Exception:
                                    st.caption(f"📎 {t.get('name', 'image')} (preview unavailable)")
                except (json.JSONDecodeError, TypeError):
                    # Old log row or malformed value -- skip silently
                    pass
            st.markdown("**AI response**")
            st.text(ai_resp)
            fb  = r.get("Feedback") or "No feedback"
            note = r.get("Feedback Note", "")
            st.markdown(f"**Feedback:** {fb}" + (f" — {note}" if note else ""))
    except Exception as e:
        st.warning(f"Could not display row {i}: {e}")


def render_admin():
    st.markdown("## 🎮 Cosmic Byte — Admin Dashboard")
    # v2.29.0: small operator-facing hint that all timestamps on this
    # dashboard are India Standard Time (UTC+5:30). The raw log on disk
    # is still UTC; the conversion happens in get_merged_log() so every
    # display surface (expander labels, calendar week/month grouping,
    # CSV export, daily digest) shows IST consistently.
    st.caption("🕒 Timestamps shown in IST (UTC+5:30). Storage on disk remains in UTC.")

    # v2.13.0: top action bar — refresh data without losing session, plus
    # explicit sign-out that clears the auth cookie. Distinct from the
    # bottom "Back to Support" button which keeps the session alive.
    # v2.24.6: added "Reset pages" button to jump every day's pagination
    # back to page 1 in one click, useful when the operator has been
    # paging through several days.
    _bar_c1, _bar_c2, _bar_c3, _bar_spacer = st.columns([1, 1, 1.2, 3.8])
    with _bar_c1:
        if st.button("🔄 Refresh data", key="admin_refresh", help="Reload conversation log without signing out"):
            st.rerun()
    with _bar_c2:
        if st.button("🚪 Sign out", key="admin_signout", help="Clear admin session and return to Support"):
            # v2.13.1: use the shared module-level _cookie_manager rather
            # than instantiating a new CookieManager (which would trip
            # StreamlitDuplicateElementKey). Guarded for embed_mode where
            # _cookie_manager is None.
            try:
                if _cookie_manager is not None:
                    _cookie_manager.delete(ADMIN_AUTH_COOKIE_NAME)
            except Exception:
                # Cookie delete failures shouldn't block sign-out; the
                # session_state clear below is the source of truth.
                pass
            st.session_state.admin_authenticated = False
            st.session_state.show_admin = False
            st.rerun()
    with _bar_c3:
        if st.button(
            "⊟ Reset pages",
            key="admin_reset_pages",
            help="Jump every day's pagination back to page 1. Does NOT close any expanders you have open -- Streamlit's st.expander state is internal and cannot be programmatically closed once you've interacted with it; click them yourself if needed.",
        ):
            # v2.24.6: clear every per-day / flat-view pagination key.
            # Convention: pagination keys are prefixed with
            # "_admin_page__" so they're easy to find and bulk-clear.
            keys_to_clear = [
                k for k in list(st.session_state.keys())
                if isinstance(k, str) and k.startswith("_admin_page__")
            ]
            for k in keys_to_clear:
                del st.session_state[k]
            st.rerun()

    st.divider()

    # v2.23.0: refresh the log from disk before snapshotting. The Discord
    # bot writes to /var/data/support_log.jsonl from a separate process and
    # never touches our in-memory st.session_state.log. Without this
    # refresh the admin dashboard would never show Discord conversations.
    #
    # We also overwrite st.session_state.log here so any subsequent
    # update_feedback() call in the same render gets the fresh data
    # (update_feedback also re-reads disk defensively, but keeping the
    # session cache in sync avoids confusing intermediate states).
    #
    # Fallback for dev environments without /var/data mounted: if disk
    # persistence is off, fall back to whatever's in-memory.
    #
    # v2.24.0: also merge in remote Discord rows from the bot's HTTP
    # API. The local refresh + remote fetch is wrapped in
    # get_merged_log(), which gracefully degrades to local-only when
    # BOT_API_URL/BOT_API_SECRET are unset (no behaviour change vs
    # v2.23 in that case). The merged list is for VIEW only; we keep
    # the unmerged local cache in st.session_state.log so any
    # update_feedback() call in this render (there shouldn't be one
    # from the admin path -- feedback widgets are chat-side -- but
    # belt-and-suspenders) targets a row index that's valid against
    # the local cache.
    # v2.40.0: get_merged_log() syncs new rows incrementally and returns a
    # memoised view -- no full re-parse and no per-session copy any more.
    log = get_merged_log()

    if not log:
        st.info("No conversations logged yet.")
        if st.button("<- Back to Support", key="admin_back_empty"):
            st.session_state.show_admin = False
            st.rerun()
        return

    # ── Filters ──
    try:
        all_dates = ["All dates"] + sorted(set(r.get("Date", "") for r in log if r.get("Date")), reverse=True)
        all_products = ["All Products"] + sorted(set(r.get("Product", "") for r in log if r.get("Product")))
        # v2.22.0: Source column (web vs discord) so Ronak can split traffic.
        # The set comprehension defaults missing values to "web" -- this matches
        # the load-time backfill in _load_log_from_disk, but belt-and-suspenders.
        all_sources = ["All sources"] + sorted(set(r.get("Source", "web") or "web" for r in log))
    except Exception:
        all_dates = ["All dates"]
        all_products = ["All Products"]
        all_sources = ["All sources"]

    col_f1, col_f2, col_f3, col_f4, col_f5, col_f6 = st.columns(6)
    with col_f1:
        selected_date = st.selectbox("Date", all_dates, key="admin_date_filter")
    with col_f2:
        selected_product = st.selectbox("Product", all_products, key="admin_product_filter")
    with col_f3:
        fb_filter = st.selectbox("Feedback", ["All", "👍 Helpful", "👎 Unhelpful", "No feedback"], key="admin_fb_filter")
    with col_f4:
        selected_source = st.selectbox("Source", all_sources, key="admin_source_filter")
    with col_f5:
        # v2.24.6: per-page selector. Bounds the scroll length on days
        # with many conversations. Streamlit's st.expander state is
        # internal and cannot be programmatically closed, so the only
        # reliable way to keep the page short is to render fewer rows
        # in the first place. Default 10 strikes a balance between
        # "see enough at once" and "no infinite scroll".
        page_size = st.selectbox(
            "Per page",
            options=[5, 10, 20, 50],
            index=1,  # default 10
            key="admin_page_size",
            help="Conversations to show per page within each day. Use Prev / Next inside each day to move between pages.",
        )
    with col_f6:
        # v2.26.0: Risk filter. The 4-level filter lets the operator
        # choose how aggressive to be about surfacing potentially-risky
        # responses. "All" shows everything (current default behaviour).
        # "🟡+ Any flag" shows even low-confidence flags (good for
        # thorough review). "🟠+ Medium+" filters to medium-and-above
        # (good for daily triage). "🔴 High only" shows only the most
        # certain-looking issues (good for quick spot-check). The risk
        # score is computed by _score_conversation_risk() at render
        # time, so this filter is consistent across reruns.
        risk_filter = st.selectbox(
            "Review risk",
            options=["All", "🟡+ Any flag", "🟠+ Medium+", "🔴 High only"],
            index=0,
            key="admin_risk_filter",
            help="Filter to conversations that scored above a risk threshold. Risk score is computed from heuristics that match common fabrication patterns (button-combo with timing, LED color claims, vague-question multi-step responses, warranty advocacy language, etc.).",
        )

    # ── Apply filters ──
    try:
        filtered = list(log)
        if selected_date != "All dates":
            filtered = [r for r in filtered if r.get("Date") == selected_date]
        if selected_product != "All Products":
            filtered = [r for r in filtered if r.get("Product") == selected_product]
        if fb_filter == "No feedback":
            filtered = [r for r in filtered if not r.get("Feedback")]
        elif fb_filter != "All":
            filtered = [r for r in filtered if r.get("Feedback") == fb_filter]
        # v2.22.0: source filter. .get(..., "web") covers pre-v2.22 rows
        # that don't have the key (same default as the backfill).
        if selected_source != "All sources":
            filtered = [r for r in filtered if (r.get("Source", "web") or "web") == selected_source]
        # v2.26.0: risk-score filter. Apply AFTER the other filters so
        # the score is only computed on rows that survived the cheaper
        # exact-match filters (date, product, feedback, source) -- this
        # avoids paying for regex evaluation on rows the operator has
        # already filtered out by other criteria.
        if risk_filter != "All":
            risk_threshold = {
                "🟡+ Any flag": 1,
                "🟠+ Medium+":  3,
                "🔴 High only": 5,
            }.get(risk_filter, 0)
            filtered = [
                r for r in filtered
                if _score_conversation_risk(
                    r.get("Customer Message", ""),
                    r.get("AI Response", "")
                )["score"] >= risk_threshold
            ]
    except Exception:
        filtered = list(log)

    # ── Metrics ──
    total     = len(filtered)
    helpful   = sum(1 for r in filtered if r.get("Feedback") == "👍 Helpful")
    unhelpful = sum(1 for r in filtered if r.get("Feedback") == "👎 Unhelpful")
    sat       = f"{round(helpful / (helpful + unhelpful) * 100)}%" if (helpful + unhelpful) > 0 else "—"

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total", total)
    m2.metric("👍 Helpful", helpful)
    m3.metric("👎 Unhelpful", unhelpful)
    m4.metric("Satisfaction", sat)
    st.divider()

    # ── Conversation list ──
    st.markdown(f"**{total} conversation{'s' if total != 1 else ''}**")

    # v2.21.0: when the dataset spans many days/weeks/months, fall through
    # to a hierarchical Month -> Week -> Day -> conversation drill-down so
    # the page doesn't become an infinite scroll. When the dataset is
    # already narrow (specific date filter, or one day's worth), keep the
    # flat list -- the hierarchy would just add unnecessary clicks.
    rows_with_idx = list(enumerate(filtered))

    distinct_dates = {r.get("Date", "") for r in filtered if r.get("Date")}
    use_flat_view = (
        selected_date != "All dates"          # specific date filter active
        or (len(filtered) <= 30 and len(distinct_dates) <= 1)  # small one-day set
    )

    if use_flat_view:
        # v2.24.6: paginate the flat list too. Most flat-view triggers
        # (specific date filter active, or small dataset) keep the row
        # count low, but a busy single day with 50+ conversations can
        # still benefit from pagination.
        _render_paginated_rows(
            rows_with_idx,
            page_key="_admin_page__flat",
            page_size=page_size,
        )
    else:
        # Hierarchical: Month -> Week -> Day -> conversation. Auto-expand
        # the most recent path so today's conversations are visible
        # without any clicks; everything else stays collapsed.
        grouped = _group_log_for_admin(rows_with_idx)
        for m_idx, month in enumerate(grouped):
            month_expanded = (m_idx == 0)  # most recent month auto-expanded
            month_header = (
                f"📅 {month['month_label']} "
                f"· {month['month_count']} conversation"
                f"{'s' if month['month_count'] != 1 else ''}"
            )
            with st.expander(month_header, expanded=month_expanded):
                for w_idx, week in enumerate(month['weeks']):
                    week_expanded = (m_idx == 0 and w_idx == 0)
                    week_header = (
                        f"📆 {week['week_label']} "
                        f"· {week['week_count']}"
                    )
                    with st.expander(week_header, expanded=week_expanded):
                        for d_idx, day in enumerate(week['days']):
                            day_expanded = (m_idx == 0 and w_idx == 0 and d_idx == 0)
                            day_header = (
                                f"📋 {day['day_label']} "
                                f"· {day['day_count']}"
                            )
                            with st.expander(day_header, expanded=day_expanded):
                                # v2.24.6: paginate per-day. The page
                                # state key includes the day_label so
                                # each day tracks its own current page
                                # independently -- moving to page 2 of
                                # "09 May" doesn't affect "08 May".
                                _render_paginated_rows(
                                    day['rows'],
                                    page_key=f"_admin_page__day__{day['day_label']}",
                                    page_size=page_size,
                                )

    st.divider()

    # ── Email & Download ──
    st.markdown("#### 📧 Email CSV Report")
    ec1, ec2 = st.columns(2)
    with ec1:
        period_label = selected_date if selected_date != "All dates" else "All data"
        subject = f"Cosmic Byte Support Log — {period_label}"
        if st.button("📧 Send CSV to thecosmicbyte2017@gmail.com", key="admin_send_email"):
            if filtered:
                try:
                    csv_bytes = build_csv_bytes(filtered)
                    ok = send_email_with_csv(csv_bytes, subject)
                    if ok:
                        st.success(f"✅ Sent {len(filtered)} rows to thecosmicbyte2017@gmail.com")
                    else:
                        st.error("Email failed — check Gmail credentials in Render env vars.")
                except Exception as e:
                    st.error(f"Error: {e}")
            else:
                st.warning("No rows to send for current filters.")
    with ec2:
        if filtered:
            try:
                csv_bytes = build_csv_bytes(filtered)
                b64 = base64.b64encode(csv_bytes).decode()
                filename = f"cb_support_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
                st.markdown(
                    f'''<a href="data:text/csv;base64,{b64}" download="{filename}"
                    style="display:inline-block;background:#FF9E1B;color:#101820;font-weight:700;font-family:'JetBrains Mono',monospace;
                    padding:8px 18px;border-radius:100px;text-decoration:none;font-size:12px;letter-spacing:0.06em;text-transform:uppercase;margin-top:4px">
                    ⬇️ Download CSV</a>''',
                    unsafe_allow_html=True
                )
            except Exception as e:
                st.error(f"CSV error: {e}")

    # ── Bulk Photo Export ──
    st.markdown("#### 📦 Export Photos (ZIP)")
    st.caption("Bundles every photo attached to the filtered conversations into a single ZIP, "
               "organised in per-session folders named `{date}_{session_id}`. "
               "Useful for batch warranty/return reviews and forwarding to couriers.")
    if filtered:
        try:
            zip_bytes, n_imgs, n_convos = build_images_zip(filtered)
            if zip_bytes:
                size_kb = len(zip_bytes) / 1024
                size_label = f"{size_kb:.0f} KB" if size_kb < 1024 else f"{size_kb/1024:.1f} MB"
                period_label = selected_date if selected_date != "All dates" else "all_dates"
                period_label = period_label.replace(" ", "-")
                zip_filename = f"cb_photos_{period_label}_{datetime.now().strftime('%Y%m%d_%H%M')}.zip"
                st.download_button(
                    label=f"📦 Download all photos ({n_imgs} from {n_convos} conversations · {size_label})",
                    data=zip_bytes,
                    file_name=zip_filename,
                    mime="application/zip",
                    key="admin_photos_zip",
                    use_container_width=False,
                )
            else:
                st.info("No photos in the filtered conversations — nothing to export.")
        except Exception as e:
            st.error(f"ZIP build error: {e}")
    else:
        st.warning("No rows match current filters — adjust the filters above to export photos.")

    st.divider()
    if st.button("<- Back to Support", key="admin_back"):
        st.session_state.show_admin = False
        st.rerun()

# ── COOKIE MANAGER (v2.13.1: SINGLE INSTANCE PER RENDER) ──
# Streamlit does NOT dedupe components by key -- a second
# stx.CookieManager(key=...) in the same render raises
# StreamlitDuplicateElementKey. So this is the ONE place the cookie
# manager is created. Both the admin auth flow (immediately below) and
# the customer history block (further down) read from this same
# instance via the module-level _cookie_manager / _cookies bindings.
# Skipped in embed_mode where third-party cookies are unreliable in
# iframes anyway.
_cookie_manager = None
_cookies = None
if not st.session_state.get("embed_mode"):
    _cookie_manager = stx.CookieManager(key="cb_cookie_mgr")
    _cookies = _cookie_manager.get_all()

# ── ADMIN LOGIN GATE ──
if st.session_state.show_admin:
    # v2.13.0/.1: try to restore admin auth from cookie BEFORE rendering
    # the login form, so a hard refresh on the admin page reuses the
    # active session instead of dumping the operator back to the
    # password screen. Reads the shared _cookies dict (set above) --
    # never re-instantiates the manager.
    #
    # v2.24.2: handle the first-render race after a hard refresh. The
    # CookieManager iframe needs ~100ms to mount and post its cookies
    # back to the script -- during that window _cookies is None. The
    # check at line below treats None the same as "no cookie present"
    # and falls straight through to the login form, so the operator
    # sees the password prompt and types into it before the iframe-
    # mount-triggered rerun has a chance to restore auth from the
    # cookie. Fix: when _cookies is None on this path AND a cookie
    # manager exists, show a brief "restoring..." state and st.stop()
    # -- the iframe mount will trigger a rerun which lands here again
    # with _cookies populated, and the auth restore below succeeds.
    # Guard with a one-rerun-only flag so a browser that blocks the
    # iframe (cookies disabled, third-party-cookie restrictions in an
    # iframe, etc.) doesn't loop forever -- the second pass falls
    # through to the login form as a graceful degradation.
    if (not st.session_state.admin_authenticated
            and _cookie_manager is not None
            and _cookies is None
            and not st.session_state.get("_admin_cookies_waited", False)):
        st.session_state._admin_cookies_waited = True
        st.info("🔐 Restoring admin session...")
        st.stop()

    if not st.session_state.admin_authenticated and _cookies:
        _admin_token = _cookies.get(ADMIN_AUTH_COOKIE_NAME)
        if _admin_token and _verify_admin_auth_token(_admin_token, ADMIN_PASSWORD):
            st.session_state.admin_authenticated = True
            # Successful restore -- clear the wait flag so a future
            # show_admin transition (e.g. Cancel -> click Admin again)
            # gets a fresh wait window.
            st.session_state.pop("_admin_cookies_waited", None)

    if not st.session_state.admin_authenticated:
        st.markdown("### 🔒 Admin Login")
        _allowed_emails = _admin_allowed_emails()
        _otp_stage = st.session_state.get("_admin_otp_stage", "enter_email")
        # Identical wording whether or not the email is whitelisted, so the
        # form never reveals which addresses are valid admins.
        _generic_sent_msg = "If that email is authorised, a login code is on its way — check your inbox."

        def _finish_admin_login():
            """Shared success path: mark authed, set the 8h cookie, rerun."""
            st.session_state.admin_authenticated = True
            st.session_state.pop("_admin_otp_stage", None)
            st.session_state.pop("_admin_otp_email", None)
            if _cookie_manager is not None:
                _cookie_manager.set(
                    ADMIN_AUTH_COOKIE_NAME,
                    _make_admin_auth_token(ADMIN_PASSWORD),
                    expires_at=datetime.now() + timedelta(hours=ADMIN_AUTH_DURATION_HOURS),
                )
                time.sleep(0.5)  # let the cookie iframe persist before rerun (see v2.24.3)
            st.session_state.pop("_admin_cookies_waited", None)
            st.rerun()

        # ---- STAGE 1: request a code (auto Email + WhatsApp) ----
        if _otp_stage == "enter_email":
            st.caption("Enter your authorised admin email. We'll send the same one-time "
                       "code to your email and WhatsApp at once.")
            id_in = st.text_input("Admin email", key="_admin_otp_email_input")
            c1, c2 = st.columns([1, 4])
            with c1:
                if st.button("Send code"):
                    identifier = (id_in or "").strip().lower()
                    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", identifier):
                        st.error("Please enter a valid email address.")
                    else:
                        state = _prune_otp_state(_load_otp_state())
                        if identifier in _allowed_emails:
                            ok, why = _otp_send_allowed(identifier, state)
                            if not ok:
                                st.error(why)
                            else:
                                otp = _generate_otp()
                                now = datetime.now()
                                phone = _admin_phone_for_email(identifier)
                                # Primary fan-out: Email + WhatsApp, same code.
                                any_ok, results = send_otp_multi(["Email", "WhatsApp"], identifier, phone, otp)
                                if any_ok:
                                    ent = state.get(identifier, {})
                                    ent["otp_hash"] = _hash_otp(otp, identifier)
                                    ent["expires"] = (now + timedelta(minutes=ADMIN_OTP_TTL_MINUTES)).isoformat()
                                    ent["verify_attempts"] = 0
                                    ent.setdefault("sends", []).append(now.isoformat())
                                    state[identifier] = ent
                                    state.setdefault("_global_sends", []).append(now.isoformat())
                                    _save_otp_state(state)
                                    st.session_state._admin_otp_stage = "enter_code"
                                    st.session_state._admin_otp_email = identifier
                                    st.session_state._admin_otp_results = dict(results)
                                    st.session_state._admin_otp_sent_at = now.timestamp()
                                    st.rerun()
                                else:
                                    _reasons = "; ".join(f"{k}: {v[1]}" for k, v in results.items() if not v[0])
                                    st.error("Couldn't send the code on any channel. "
                                             f"{_reasons} (This attempt was NOT counted "
                                             "against your limit.)")
                        else:
                            # Non-whitelisted: advance anyway so the UI reveals nothing.
                            st.session_state._admin_otp_stage = "enter_code"
                            st.session_state._admin_otp_email = identifier
                            st.session_state._admin_otp_results = {}
                            st.session_state._admin_otp_sent_at = datetime.now().timestamp()
                            st.rerun()
            with c2:
                if st.button("Cancel"):
                    st.session_state.show_admin = False
                    st.session_state.pop("_admin_otp_stage", None)
                    st.rerun()

            # Optional break-glass: only shown if explicitly enabled via env.
            if get_secret("ADMIN_ALLOW_PASSWORD_FALLBACK", "false").lower() == "true":
                with st.expander("Trouble receiving the code? (emergency password login)"):
                    # v2.36.0: show which email backends are configured (no secret
                    # values revealed) so delivery problems are diagnosable in-app.
                    _has_brevo = bool(get_secret("BREVO_API_KEY"))
                    _has_gmail = bool(get_secret("GMAIL_SENDER")) and bool(get_secret("GMAIL_APP_PASSWORD"))
                    st.caption(
                        f"Email backends detected — Brevo API key: "
                        f"{'yes' if _has_brevo else 'NO'} · Gmail SMTP creds: "
                        f"{'yes' if _has_gmail else 'NO'}. "
                        + ("At least one path is configured; if codes still don't "
                           "arrive, check spam and the server logs."
                           if (_has_brevo or _has_gmail)
                           else "NEITHER is configured — that's why no code can be "
                                "sent. Set BREVO_API_KEY (or GMAIL_SENDER + "
                                "GMAIL_APP_PASSWORD) in the Render environment.")
                    )
                    pwd = st.text_input("Admin password", type="password", key="_admin_pwd_fallback")
                    if st.button("Login with password"):
                        if pwd == ADMIN_PASSWORD:
                            _finish_admin_login()
                        else:
                            st.error("Incorrect password")
            st.stop()

        # ---- STAGE 2: enter the code ----
        else:
            target = st.session_state.get("_admin_otp_email", "")
            _results = st.session_state.get("_admin_otp_results", {})
            _ok_channels = [k for k, v in _results.items() if v[0]]
            if _ok_channels:
                st.caption(f"Enter the {ADMIN_OTP_LENGTH}-digit code sent via "
                           f"{' and '.join(_ok_channels)}. It expires in "
                           f"{ADMIN_OTP_TTL_MINUTES} minutes.")
            else:
                st.caption(f"Enter the {ADMIN_OTP_LENGTH}-digit code. It expires in "
                           f"{ADMIN_OTP_TTL_MINUTES} minutes.")
            _failed = [(k, v[1]) for k, v in _results.items() if not v[0]]
            if _failed:
                st.caption("⚠ " + " · ".join(f"{k} failed: {why}" for k, why in _failed))
            code_in = st.text_input("Login code", max_chars=ADMIN_OTP_LENGTH, key="_admin_otp_code_input")
            c1, c2, c3 = st.columns([1, 1, 3])
            with c1:
                if st.button("Verify"):
                    state = _prune_otp_state(_load_otp_state())
                    ent = state.get(target, {})
                    if not ent or "otp_hash" not in ent:
                        st.error("No active code for that login. Please request a new one.")
                    else:
                        expired = False
                        try:
                            expired = datetime.fromisoformat(ent["expires"]) < datetime.now()
                        except Exception:
                            expired = True
                        if expired:
                            st.error("That code has expired. Please request a new one.")
                            state.pop(target, None); _save_otp_state(state)
                        elif ent.get("verify_attempts", 0) >= ADMIN_OTP_MAX_VERIFY_ATTEMPTS:
                            st.error("Too many incorrect attempts. Please request a new code.")
                            state.pop(target, None); _save_otp_state(state)
                        elif hmac.compare_digest(ent["otp_hash"], _hash_otp((code_in or "").strip(), target)):
                            state.pop(target, None); _save_otp_state(state)  # burn the code on success
                            _finish_admin_login()
                        else:
                            ent["verify_attempts"] = ent.get("verify_attempts", 0) + 1
                            remaining = ADMIN_OTP_MAX_VERIFY_ATTEMPTS - ent["verify_attempts"]
                            state[target] = ent; _save_otp_state(state)
                            if remaining > 0:
                                st.error(f"Incorrect code. {remaining} attempt(s) left.")
                            else:
                                st.error("Too many incorrect attempts. Please request a new code.")
            with c2:
                if st.button("Resend via SMS"):
                    # Failover: re-send a fresh code via Email + SMS (per the
                    # "resend -> Email+SMS" flow). The latest code wins.
                    state = _prune_otp_state(_load_otp_state())
                    if target in _allowed_emails:
                        ok, why = _otp_send_allowed(target, state)
                        if not ok:
                            st.error(why)
                        else:
                            otp = _generate_otp()
                            now = datetime.now()
                            phone = _admin_phone_for_email(target)
                            any_ok, results = send_otp_multi(["Email", "SMS"], target, phone, otp)
                            if any_ok:
                                ent = state.get(target, {})
                                ent["otp_hash"] = _hash_otp(otp, target)
                                ent["expires"] = (now + timedelta(minutes=ADMIN_OTP_TTL_MINUTES)).isoformat()
                                ent["verify_attempts"] = 0
                                ent.setdefault("sends", []).append(now.isoformat())
                                state[target] = ent
                                state.setdefault("_global_sends", []).append(now.isoformat())
                                _save_otp_state(state)
                                st.session_state._admin_otp_results = dict(results)
                                st.session_state._admin_otp_sent_at = now.timestamp()
                                st.rerun()
                            else:
                                _reasons = "; ".join(f"{k}: {v[1]}" for k, v in results.items() if not v[0])
                                st.error(f"Resend failed on all channels. {_reasons}")
                    else:
                        st.rerun()  # non-whitelisted: reveal nothing
            with c3:
                if st.button("Cancel"):
                    st.session_state.show_admin = False
                    st.session_state.pop("_admin_otp_stage", None)
                    st.session_state.pop("_admin_otp_email", None)
                    st.session_state.pop("_admin_otp_results", None)
                    st.rerun()
            st.stop()
    else:
        render_admin()
        st.stop()

# ── BROWSER-PERSISTENT HISTORY: COOKIE + REHYDRATION (v2.12.0) ──
# Skipped in embed mode -- third-party cookies are blocked by default in
# iframes on modern browsers (Chrome, Safari, Firefox), so cookie persistence
# is unreliable there. Embed-mode visits are one-shot anyway.
#
# Note on the first-render quirk: the CookieManager component returns None
# from get_all() until its iframe has mounted (one extra Streamlit rerun).
# We treat None as "not yet loaded" and skip rehydration on that pass; the
# next rerun has the cookies and rehydrates normally.
#
# v2.13.1: this block uses the module-level _cookie_manager / _cookies that
# were instantiated once before the admin gate. It does NOT create its own
# CookieManager (which would trigger StreamlitDuplicateElementKey).
if not st.session_state.get("embed_mode") and _cookie_manager is not None:
    if _cookies is not None:
        _bid = _cookies.get(HISTORY_COOKIE_NAME)
        if not _bid:
            # New visitor — mint an ID. Cookie expiry = 2x history window so
            # a returning visitor whose history is still alive has a valid
            # cookie waiting for them.
            _bid = str(uuid.uuid4())
            _cookie_manager.set(
                HISTORY_COOKIE_NAME,
                _bid,
                expires_at=datetime.now() + timedelta(days=HISTORY_EXPIRY_DAYS * 2),
            )
        st.session_state.browser_id = _bid

        # Rehydrate this product's history once per (browser_id | product)
        # combination; the marker prevents re-rehydration on every rerun.
        _current_product = st.session_state.selected_product
        _marker = f"{_bid}|{_current_product}"
        if st.session_state.get("_history_restored_for") != _marker:
            _entry = _load_history(_bid, _current_product)
            if _entry and _entry.get("messages") and not st.session_state.messages:
                st.session_state.messages = list(_entry["messages"])
                # Stash timestamp so the toast below can render once.
                st.session_state._restored_from = _entry.get("updated_at")
                st.session_state._restored_shown = False
            st.session_state._history_restored_for = _marker

        # Sweep expired entries opportunistically.
        _purge_expired()

    # One-time toast notice for the customer that history was restored.
    if st.session_state.get("_restored_from") and not st.session_state.get("_restored_shown"):
        _restored_dt = st.session_state["_restored_from"]
        if isinstance(_restored_dt, datetime):
            st.toast(
                f"💬 Restored your conversation from {_restored_dt.strftime('%d %b')}",
                icon="💬",
            )
        st.session_state._restored_shown = True

# ── HEADER ──
st.markdown(f"""
<div class="cb-header">
    <div class="cb-brand">
        <img src="{CB_LOGO}" alt="Cosmic Byte" style="width:46px;height:46px;object-fit:contain;display:block;"/>
    </div>
    <div class="cb-live-badge"><span class="status-dot"></span>Support Live</div>
</div>
""", unsafe_allow_html=True)

# ── PRODUCT SELECTOR ──
st.markdown('<div class="cb-label">Select your product</div>', unsafe_allow_html=True)

# Product change handler — only fires when user ACTUALLY changes the dropdown
def _on_product_change():
    new_product = st.session_state.get("product_dropdown", "All Products")
    if new_product != st.session_state.selected_product:
        # Save the current product's history before switching away. Skipped in
        # embed mode (cookies unreliable in iframes -> no browser_id).
        bid = st.session_state.get("browser_id")
        if bid and not st.session_state.get("embed_mode") and st.session_state.messages:
            _save_history(bid, st.session_state.selected_product, st.session_state.messages)

        st.session_state.selected_product = new_product
        st.session_state.messages = []
        st.session_state.row_nums = []
        st.session_state.feedback_given = {}
        st.session_state.input_key += 1
        st.session_state.session_id = str(uuid.uuid4())[:8]
        # Clear the rehydration markers so the new product's history loads on
        # the next render (handled by the cookie+rehydration block).
        st.session_state.pop("_history_restored_for", None)
        st.session_state.pop("_restored_from", None)
        st.session_state.pop("_restored_shown", None)

# In embed mode (iframe on product page), product is locked to URL param — no dropdown
if not st.session_state.get("embed_mode"):
    st.selectbox(
        "Product",
        PRODUCTS,
        index=PRODUCTS.index(st.session_state.selected_product),
        label_visibility="collapsed",
        key="product_dropdown",
        on_change=_on_product_change
    )

st.divider()

# ── WELCOME ──
if not st.session_state.messages:
    product = st.session_state.selected_product
    welcome = "👋 Hi. I'm the Cosmic Byte support assistant. Before I help, could you tell me which exact Cosmic Byte product you have and what issue you are facing?" if product == "All Products" else f"👋 Hi! I'm here to help with your Cosmic Byte <strong>{product}</strong>. Could you tell me what issue you are facing? I'll do my best to help you fix it right away."

    st.markdown(f"""
    <div class="msg-bot">
        <div class="msg-bot-icon">⚡</div>
        <div class="msg-bot-bubble">
            <div class="msg-bot-name">Cosmic Byte Support</div>
            {welcome}
        </div>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div class="cb-label" style="margin-top:14px">Common questions</div>', unsafe_allow_html=True)
    quick_qs = QUICK_QUESTIONS.get(product, QUICK_QUESTIONS["All Products"])
    q_cols = st.columns(len(quick_qs))
    for i, qq in enumerate(quick_qs):
        with q_cols[i]:
            if st.button(qq, key=f"qq_{i}_{product}"):
                st.session_state.messages.append({"role": "user", "content": qq})
                st.session_state.input_key += 1
                st.rerun()

# ── CHAT HISTORY + FEEDBACK ──
# WebSocket bandwidth control (v2.39.0): Streamlit re-transmits every rendered
# element over the WebSocket on each rerun, so re-rendering the ENTIRE history
# every time is the main driver of WebSocket egress (worst on long / persisted
# returning-customer chats). We render only the most recent RENDER_WINDOW
# messages by default; older ones are skipped entirely (not rendered = not sent)
# until the customer clicks "show earlier". NOTE: a collapsed st.expander would
# NOT help — Streamlit still transmits collapsed content; the only real saving is
# to not render the skipped messages at all.
RENDER_WINDOW = 12
_all_msgs = st.session_state.messages
_start_idx = 0
if len(_all_msgs) > RENDER_WINDOW and not st.session_state.get("show_full_history"):
    _start_idx = len(_all_msgs) - RENDER_WINDOW
    _hidden = _start_idx
    if st.button(
        f"↑ Show earlier {_hidden} message{'s' if _hidden != 1 else ''}",
        key="show_earlier_history",
    ):
        st.session_state.show_full_history = True
        st.rerun()

# Feedback keys are indexed by assistant-message ordinal (fb_0, fb_1, ...), so we
# must account for any assistant messages we skip to keep those keys stable.
ai_response_index = sum(1 for _m in _all_msgs[:_start_idx] if _m["role"] != "user")
for idx, msg in enumerate(st.session_state.messages):
    if idx < _start_idx:
        continue
    if msg["role"] == "user":
        st.markdown(f"""
        <div class="msg-user">
            <div class="msg-user-bubble">{msg["content"]}</div>
        </div>""", unsafe_allow_html=True)
        # If the customer attached images, render small thumbnails right under
        # the message bubble so the chat history reflects what was sent.
        if msg.get("images"):
            thumb_cols = st.columns(min(4, len(msg["images"])))
            for ti, img in enumerate(msg["images"]):
                with thumb_cols[ti % len(thumb_cols)]:
                    try:
                        img_bytes = base64.b64decode(img["data"])
                        st.image(img_bytes, caption=img.get("name", ""), width=180)
                    except Exception:
                        st.caption(f"📎 {img.get('name', 'attached image')}")
    else:
        st.markdown(f"""
        <div class="msg-bot">
            <div class="msg-bot-icon">⚡</div>
            <div class="msg-bot-bubble">
                <div class="msg-bot-name">Cosmic Byte Support</div>
                {msg["content"]}
            </div>
        </div>""", unsafe_allow_html=True)

        # Feedback buttons per AI response
        fb_key = f"fb_{ai_response_index}"
        if fb_key not in st.session_state.feedback_given:
            col1, col2, col3 = st.columns([1, 1, 6])
            with col1:
                if st.button("👍", key=f"up_{ai_response_index}"):
                    row = msg.get("log_idx")
                    update_feedback(row, "👍 Helpful")
                    st.session_state.feedback_given[fb_key] = "👍"
            with col2:
                if st.button("👎", key=f"dn_{ai_response_index}"):
                    st.session_state.feedback_given[fb_key] = "👎_pending"
        elif st.session_state.feedback_given.get(fb_key) == "👎_pending":
            with st.form(key=f"fb_form_{ai_response_index}", clear_on_submit=True):
                note = st.text_input("What was wrong with this answer?", placeholder="e.g. Wrong steps, missing info...")
                submitted = st.form_submit_button("Submit feedback")
                if submitted:
                    row = msg.get("log_idx")
                    update_feedback(row, "👎 Unhelpful", note)
                    st.session_state.feedback_given[fb_key] = f"👎 - {note}"
        else:
            st.markdown(f"<p style='font-size:11px;color:#8a92a3;margin:2px 0 10px'>Thanks for your feedback: {st.session_state.feedback_given.get(fb_key, '')}</p>", unsafe_allow_html=True)

        ai_response_index += 1

# ── MANAGE HISTORY (v2.12.0) ──
# Visible only when there are messages AND we're not in embed mode AND a
# browser_id has been established. Lets the customer wipe their stored
# conversation for the current product.
if (
    st.session_state.messages
    and not st.session_state.get("embed_mode")
    and st.session_state.get("browser_id")
):
    with st.expander("🕘 Manage chat history", expanded=False):
        st.caption(
            f"Your chat for **{st.session_state.selected_product}** is "
            f"remembered on this browser for {HISTORY_EXPIRY_DAYS} days. "
            f"Image attachments are not saved."
        )
        if st.button("🗑️ Clear my chat history for this product", key="clear_history_btn"):
            _clear_history(
                st.session_state.browser_id,
                st.session_state.selected_product,
            )
            st.session_state.messages = []
            st.session_state.row_nums = []
            st.session_state.feedback_given = {}
            st.session_state.pop("_restored_from", None)
            st.session_state.pop("_restored_shown", None)
            st.session_state.pop("_history_restored_for", None)
            st.toast("History cleared.", icon="🗑️")
            st.rerun()

# ── AI RESPONSE ──
if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
    user_question = st.session_state.messages[-1]["content"]
    product = st.session_state.selected_product
    # For "All Products" mode: smart KB injection to avoid sending 27K tokens.
    # 1. If specific products are mentioned → inject only those KBs (e.g. comparison)
    # 2. If recommendation/comparison intent but no specific product → inject compact catalogue
    # 3. If nothing detected yet → empty (bot will ask which product)
    if product == "All Products":
        detected_list, is_rec = detect_products_from_message(st.session_state.messages)
        if detected_list:
            # Inject KB for every mentioned product (e.g. both sides of a comparison)
            knowledge = "\n\n".join(
                f"=== {p} ===\n{KNOWLEDGE_BASE[p]}"
                for p in detected_list if p in KNOWLEDGE_BASE
            )
        elif is_rec:
            # Recommendation query with no specific product — send compact catalogue
            knowledge = CATALOGUE_ALL
        else:
            knowledge = ""  # Bot will ask which product the customer has
    else:
        knowledge = KNOWLEDGE_BASE.get(product, "")

    with st.spinner(""):
        try:
            # Trim history to last 8 messages (4 turns) to control token costs.
            # KB stays in first message; middle history is pruned on long chats.
            #
            # v2.23.2: the previous trim `all_msgs[:1] + all_msgs[-(MAX_HISTORY-1):]`
            # could produce two consecutive user messages at the head→tail seam.
            # We always reach this code with the last message being the user's
            # just-appended question, so len(all_msgs) is always odd. For odd
            # lengths > MAX_HISTORY (9, 11, 13, ...) the index `-(MAX_HISTORY-1)`
            # lands on a user message, giving us [user(msg0), user(msg-7), asst, ...]
            # and a 400 from Anthropic's API ("messages: roles must alternate").
            #
            # Fix: check the role at the head→tail seam and shave one message
            # off the front of the tail if it would create a same-role adjacency.
            # Trimmed length is therefore <= MAX_HISTORY (sometimes MAX_HISTORY-1
            # in the alternation-fix case), and alternation is guaranteed.
            MAX_HISTORY = 8
            all_msgs = st.session_state.messages
            if len(all_msgs) > MAX_HISTORY:
                head = all_msgs[:1]
                tail_size = MAX_HISTORY - 1
                # If the tail would start with the same role as the head's last
                # message, drop one to shift parity. Loop defensively in case
                # the messages list is ever non-strictly-alternating for some
                # other reason.
                while tail_size > 0 and all_msgs[-tail_size]["role"] == head[-1]["role"]:
                    tail_size -= 1
                trimmed = head + all_msgs[-tail_size:] if tail_size > 0 else head
            else:
                trimmed = all_msgs

            api_messages = []
            for m in trimmed:
                role = "user" if m["role"] == "user" else "assistant"
                # Assistant messages stay as plain text. User messages with
                # attached images become a content list with text + image blocks.
                if role == "user" and m.get("images"):
                    blocks = [{"type": "text", "text": m["content"]}]
                    for img in m["images"]:
                        blocks.append({
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": img["media_type"],
                                "data": img["data"],
                            },
                        })
                    api_messages.append({"role": role, "content": blocks})
                else:
                    api_messages.append({"role": role, "content": m["content"]})

            # Inject KB + buy link into first user message only
            buy_link = PRODUCT_URLS.get(product, "https://www.thecosmicbyte.com/product-category/gaming-controllers/")
            buy_info = f"""
⚠️ OFFICIAL BUY LINK (use this EXACT URL — do NOT modify, do NOT search for a different one):
{buy_link}
COUPON: ONLINEPAY (10% off online payments — always mention this)
""" if product != "All Products" else ""

            # The first user message may now be either a plain string or a
            # content list (if images were attached on the very first turn).
            # Either way, we need to inject the KB + buy info around the
            # original customer text. Find the text block (or use the string)
            # and wrap it; leave any image blocks intact.
            first = api_messages[0]
            if isinstance(first["content"], str):
                original_text = first["content"]
                first["content"] = f"""PRODUCT SELECTED: {product}

KNOWLEDGE BASE (product manuals):
{knowledge}
{buy_info}

CUSTOMER MESSAGE: {original_text}"""
            else:
                # Content is a list of blocks. Find the text block, wrap it.
                for blk in first["content"]:
                    if blk.get("type") == "text":
                        original_text = blk["text"]
                        blk["text"] = f"""PRODUCT SELECTED: {product}

KNOWLEDGE BASE (product manuals):
{knowledge}
{buy_info}

CUSTOMER MESSAGE: {original_text}

(NOTE: The customer attached one or more images with this message. Examine each image carefully and incorporate what you see into your response per the VISUAL EVIDENCE HANDLING rule in your system prompt.)"""
                        break

            # Third-party brand handling:
            #   - If we have a structured manual for the brand in THIRD_PARTY_BRAND_MANUALS,
            #     inject it directly into the system prompt and skip web search. The manual
            #     is authoritative for what CB sells; no point paying for a web call.
            #   - If we don't have a manual (e.g. Cherry MX, Brook, Fanatec, Thrustmaster),
            #     fall back to web search so the AI can still answer accurately.
            #
            # v2.25.0: build the full system text as a string first (same
            # logic as before), then wrap it in a single cache_control
            # text block so Anthropic caches the system prompt across
            # calls. Cache reads cost 10% of base input -- 90% savings
            # on the system+knowledge portion, which is the bulk of input
            # tokens. Cache write costs 1.25x base, breaking even after
            # ~1.25 reuses within the 5-minute TTL window. Cosmic Byte's
            # traffic pattern (many customers asking about the same
            # product within a few minutes) hits this break-even
            # comfortably for hot products.
            third_party = detect_third_party_brand(user_question)
            system_text = SYSTEM_PROMPT + "\n\nPRODUCT KNOWLEDGE:\n" + knowledge

            api_kwargs = dict(
                model="claude-haiku-4-5-20251001",
                max_tokens=1500,
                messages=api_messages,
            )
            if third_party:
                brand_manual = THIRD_PARTY_BRAND_MANUALS.get(third_party)
                if brand_manual:
                    # We have authoritative info for this brand -- inject the manual.
                    system_text += (
                        f"\n\n=== THIRD-PARTY BRAND MANUAL: {third_party} ===\n"
                        f"The customer is asking about {third_party}, a third-party brand sold on thecosmicbyte.com. "
                        f"Use the manual below as your AUTHORITATIVE source for what CB sells, compatibility, "
                        f"variants, pricing ranges and policies. Do NOT contradict it with outside info. "
                        f"For questions outside this manual's scope (e.g. very recent product launches by the brand), "
                        f"refer the customer to the brand site URL listed in the manual or to the CB product page. "
                        f"Always link back to thecosmicbyte.com for purchasing.\n\n"
                        f"{brand_manual}"
                    )
                else:
                    # No manual on file -- fall back to web search.
                    api_kwargs["tools"] = [{"type": "web_search_20250305", "name": "web_search"}]
                    system_text += (
                        f"\n\nThe customer is asking about {third_party} — a third-party brand sold on thecosmicbyte.com. "
                        f"Use web search to find accurate specs, compatibility and support info. "
                        f"Always link back to thecosmicbyte.com for purchasing."
                    )

            # v2.25.0: wrap the assembled system text in a single cached
            # text block. Anthropic caches everything up to and including
            # this block (tools + system + the implicit prefix), so the
            # first call about each (product, brand) combo writes the
            # cache (paying 1.25x for that portion) and every subsequent
            # call within the 5-minute TTL hits the cache (paying 0.1x).
            #
            # Haiku 4.5's cache minimum is 4096 tokens. Our system_text
            # (SYSTEM_PROMPT + product manual slice + optional brand
            # manual) reliably exceeds this for any production query.
            # If a query ever produces a system_text below 4096 tokens,
            # the API request still succeeds and we just silently pay
            # full price on that one call -- no harm done.
            #
            # Output quality is unaffected: the model still processes
            # the full input identically, the cache only reuses the
            # pre-computed key-value cache for the cached prefix.
            api_kwargs["system"] = [
                {
                    "type": "text",
                    "text": system_text,
                    "cache_control": {"type": "ephemeral", "ttl": "1h"},
                }
            ]

            response = client.messages.create(**api_kwargs)
            # Extract text from response (may contain tool use blocks)
            answer = ""
            for block in response.content:
                if hasattr(block, "text"):
                    answer += block.text
            if not answer:
                answer = "I was unable to get a response. Please try again or contact us at cc@thecosmicbyte.com."
            # Log conversation and store index directly in message
            # Annotate logged question with image count so analytics can see
            # which queries included visual evidence.
            last_user_msg = st.session_state.messages[-1]
            n_imgs = len(last_user_msg.get("images", []))
            logged_question = user_question + (f" [+{n_imgs} image(s) attached]" if n_imgs else "")
            row_num = log_conversation(
                st.session_state.session_id,
                product,
                logged_question,
                answer,
                images=last_user_msg.get("images"),
                client_ip=_get_client_ip(),
            )
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "log_idx": row_num
            })
            # v2.12.0: persist this turn so a returning customer can pick up
            # where they left off. Skipped in embed mode (no browser_id).
            _bid_save = st.session_state.get("browser_id")
            if _bid_save and not st.session_state.get("embed_mode"):
                _save_history(_bid_save, product, st.session_state.messages)
            st.rerun()

        except Exception as e:
            st.error("Unable to connect. Please try again or visit thecosmicbyte.com/raise-a-ticket/")
            # ── DIAGNOSTICS: surface the real error so we can debug ──
            # Hidden behind an expander so the customer-facing UX stays clean.
            # Remove or comment out once the underlying issue is resolved.
            import traceback
            with st.expander("🔧 Technical details (for support diagnosis)", expanded=True):
                st.write(f"**Error type:** `{type(e).__name__}`")
                st.write(f"**Error message:** {str(e)}")
                # Most common Anthropic SDK errors expose a status_code / response
                if hasattr(e, "status_code"):
                    st.write(f"**HTTP status:** `{e.status_code}`")
                if hasattr(e, "response") and hasattr(e.response, "text"):
                    st.code(e.response.text[:2000], language="json")
                st.write("**Full traceback:**")
                st.code(traceback.format_exc(), language="python")
            # Also print to server logs (visible in Streamlit Cloud / wherever deployed)
            print(f"[support_portal_v2 error] {type(e).__name__}: {e}", flush=True)
            print(traceback.format_exc(), flush=True)

# ── INPUT ──
st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)
st.markdown("<p style='font-size:10px;color:#8a92a3;margin:0 0 4px'>Press Enter or click Send to submit. You can attach up to 4 photos of your product / issue (PNG/JPG/WebP, max 5MB each).</p>", unsafe_allow_html=True)
with st.form(key=f"chat_form_{st.session_state.input_key}", clear_on_submit=True):
    col_input, col_btn = st.columns([5, 1])
    with col_input:
        user_input = st.text_input("Ask", placeholder=f"Describe your issue with your {st.session_state.selected_product}...",
                                    label_visibility="collapsed")
    with col_btn:
        submitted = st.form_submit_button("Send ->", use_container_width=True)
    uploaded_files = st.file_uploader(
        "📎 Attach photos of your product or issue (optional) — up to 4 images, 5MB each",
        type=["png", "jpg", "jpeg", "webp", "gif"],
        accept_multiple_files=True,
        key=f"uploader_{st.session_state.input_key}",
        help="Supported: PNG, JPG, WebP, GIF. Max 4 images, 5MB per file.",
    )
    if submitted and (user_input.strip() or uploaded_files):
        # Validate + base64-encode any attached images. Cap at 4 images, 5MB each
        # (Anthropic API limit). Skip oversized files with a friendly warning.
        image_payloads = []
        skipped = []
        if uploaded_files:
            for uf in uploaded_files[:4]:
                raw = uf.getvalue()
                if len(raw) > 5 * 1024 * 1024:
                    skipped.append(f"{uf.name} (over 5MB)")
                    continue
                # Map content_type to media_type Anthropic accepts.
                ct = (uf.type or "").lower()
                if ct in ("image/jpeg", "image/jpg"):
                    media_type = "image/jpeg"
                elif ct == "image/png":
                    media_type = "image/png"
                elif ct == "image/webp":
                    media_type = "image/webp"
                elif ct == "image/gif":
                    media_type = "image/gif"
                else:
                    # Fallback: try to detect via PIL
                    try:
                        with _PILImage.open(_io.BytesIO(raw)) as im:
                            fmt = (im.format or "").lower()
                            if fmt == "jpeg":
                                media_type = "image/jpeg"
                            elif fmt == "png":
                                media_type = "image/png"
                            elif fmt == "webp":
                                media_type = "image/webp"
                            elif fmt == "gif":
                                media_type = "image/gif"
                            else:
                                skipped.append(f"{uf.name} (unsupported format)")
                                continue
                    except Exception:
                        skipped.append(f"{uf.name} (unreadable)")
                        continue
                b64 = base64.b64encode(raw).decode("ascii")
                image_payloads.append({"data": b64, "media_type": media_type, "name": uf.name})
            if len(uploaded_files) > 4:
                skipped.append(f"{len(uploaded_files) - 4} extra file(s) — only first 4 sent")
        if skipped:
            st.warning("Some attachments were skipped: " + "; ".join(skipped))
        msg = {"role": "user", "content": user_input.strip() or "(image attached — please look at it)"}
        if image_payloads:
            msg["images"] = image_payloads
        st.session_state.messages.append(msg)
        st.session_state.input_key += 1
        st.rerun()

if st.session_state.messages:
    col1, col2 = st.columns([3, 1])
    with col2:
        if st.button("Clear chat", key="clear"):
            st.session_state.messages = []
            st.session_state.feedback_given = {}
            st.session_state.session_id = str(uuid.uuid4())[:8]
            st.session_state.input_key += 1
            st.rerun()

# ── DISCLAIMER ──
st.markdown("""
<div style="
    margin-top: 1.5rem;
    background: rgba(255,158,27,0.10);
    border: 1px solid #2b3744;
    border-left: 3px solid #FF9E1B;
    border-radius: 8px;
    padding: 10px 14px;
    font-size: 11px;
    color: #c4c9d4;
    line-height: 1.6;
    font-family: 'Sora', sans-serif;
">
    <span style="color:#FF9E1B;font-weight:700;">⚠ AI Disclaimer:</span>
    This support chat is powered by AI and is intended to provide general guidance based on Cosmic Byte product manuals.
    Responses may not always be accurate, complete, or up to date.
    For warranty claims, order issues, returns, or any official matter, please contact our support team directly.
    Cosmic Byte is not liable for any decisions made solely based on AI-generated responses.
    Photos you attach are retained briefly with your conversation for support quality review.
</div>
""", unsafe_allow_html=True)

# ── FOOTER (v2.41.0: brand-guideline footer, mirrors warranty.thecosmicbyte.com) ──
st.markdown("""
<div class="cb-footer">
  <div class="cb-footer-row">
    <div class="cb-footer-help"><strong>Need more help?</strong> Our team replies Mon–Sat, 10am–6pm.</div>
    <div class="cb-footer-actions">
      <a class="cb-btn cb-btn-primary" href="https://warranty.thecosmicbyte.com" target="_blank">Warranty claim</a>
      <a class="cb-btn cb-btn-ghost" href="mailto:cc@thecosmicbyte.com">Email</a>
      <a class="cb-btn cb-btn-ghost" href="tel:+917351615161">+91 7351615161</a>
    </div>
  </div>
  <div class="cb-footer-meta">
    <span class="cb-footer-tag">Built with <span class="heart">♥</span> in Pune, India</span>
    <span>
      <a href="https://www.thecosmicbyte.com" target="_blank">thecosmicbyte.com</a>
      &nbsp;·&nbsp;
      <a href="https://www.thecosmicbyte.com/warranty-claim-policy-procedure" target="_blank">Warranty policy</a>
      &nbsp;·&nbsp; <span style="opacity:.7">v__VERSION_PLACEHOLDER__</span>
    </span>
  </div>
</div>
""".replace("__VERSION_PLACEHOLDER__", __version__), unsafe_allow_html=True)

# Admin access is no longer a visible button (v2.37.0).
# Open the admin panel by visiting the portal with ?admin in the URL,
# e.g. https://ai.thecosmicbyte.com/?admin  (or ?admin=YOURKEY if the
# ADMIN_URL_KEY env var is set). The OTP login still gates real access.
