# CHANGELOG

<!-- version list -->

## v1.77.0 (2026-12-30)

### Features

- Add the Dynalogic carrier
  ([`dd75a21`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/dd75a21fea2afe26e858a002bb696bb32ad960a2))


## v1.76.2 (2026-12-22)

### Bug Fixes

- Skip the server-side lookup for DPD account parcels only
  ([`00addc8`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/00addc85a3da7d14e30aa65fbd720be50aaf5efd))


## v1.76.1 (2026-12-22)

### Bug Fixes

- Ignore reported sync failures of server-synced accounts
  ([`ee1bb10`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/ee1bb1089c1cc5d41dd951d5903c8e44b0526358))

- Use a browser-synced account in the sync failure route test
  ([`7cab8f7`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/7cab8f75539757b46dd96c919cecfbd5fe9b2e7b))


## v1.76.0 (2026-12-22)

### Features

- Show extension sync failures on the account and keep Kasm up to date
  ([`ca572c2`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/ca572c2ed120c6b55082d43f6f90198b3f385379))


## v1.75.0 (2026-12-22)

### Features

- Alert when a carrier account stops syncing
  ([`95232c9`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/95232c92f6d0f3b854a9ebf7fb05c7b2a9b64d90))


## v1.74.3 (2026-12-22)

### Bug Fixes

- Show an announced PostNL parcel as pre-transit instead of unknown
  ([`233f0a2`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/233f0a23dbd4874c55ed488675c8dcd0b653ad96))


## v1.74.2 (2026-12-22)

### Bug Fixes

- Log in on PostNL's new Auth0 login page
  ([`4d0414e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/4d0414ef09450bcb930440cc1c18c117985c3f11))


## v1.74.1 (2026-12-22)

### Bug Fixes

- Alert on a Cloudflare challenge only when it does not clear
  ([`85adec3`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/85adec3650fd278d4537404ea205540c8c4a5f1a))


## v1.74.0 (2026-11-19)

### Features

- **cf-watch**: Capture DPD window screenshots every 15s
  ([`df721eb`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/df721ebbd8a5d8f20893dc4a1a394c18179711e8))


## v1.73.5 (2026-11-19)

### Bug Fixes

- Dismiss DPD cookie banner and log in when parcels page is logged out
  ([`b6c9100`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/b6c91004b32f7dcbda0550133a0cab38d206b5b5))


## v1.73.4 (2026-11-19)

### Bug Fixes

- Re-check DPD login and Turnstile after Cloudflare solve
  ([`b49a178`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/b49a17885a5d7e9cdbe536fcd96e5a1441aa2129))


## v1.73.3 (2026-11-18)

### Bug Fixes

- Close sync tab after a solved Cloudflare challenge
  ([`a8ee020`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a8ee0206dd38f6576b745bfd57dcad0cd23c60fa))

### Chores

- Add capture-only Cloudflare challenge watcher for the Kasm browser
  ([`23b0dc2`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/23b0dc2e08bf05a10a5cadaaae46bd11809809c8))

- Click the Turnstile checkbox from the cf-watch watcher
  ([`3b2fdbe`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/3b2fdbe0028a21433b58a6429b5ee3c4b8240e47))


## v1.73.2 (2026-10-19)

### Bug Fixes

- Keep Amazon cookies between extension syncs
  ([`16e5642`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/16e56429498d31c671fb75cb0a3f594e11e284d9))


## v1.73.1 (2026-10-19)

### Bug Fixes

- Get past Amazon's passkey challenge during extension login
  ([`eaad380`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/eaad3804b9c03c8c65461ddc3a4438f86d47f4c9))

### Continuous Integration

- Pin Python 3.13 for uv
  ([`f2d0997`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/f2d099767d8b006c2d11860318a40799077f29c3))


## v1.73.0 (2026-09-30)

### Features

- Detect and prompt for missing postal/pod codes
  ([`d43c363`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/d43c36367e5869a0f26a8cbcaecaa453b8c64f9c))


## v1.72.0 (2026-09-30)

### Features

- Merge GoFo last-mile handoff into Cainiao tracking
  ([`6cedc0b`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/6cedc0b4066b18b9b1a863bd44a871d4707838e9))


## v1.71.0 (2026-09-30)

### Features

- Add GoFo carrier
  ([`e6d7c16`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e6d7c1658b3d0e0571a0735f586a4936869037cc))


## v1.70.1 (2026-09-17)

### Bug Fixes

- Follow Cainiao's copyRealMailNo pivot for AliExpress placeholder numbers
  ([`825c4a2`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/825c4a24c8795126cbb74d1ba11c62742fd70e7b))


## v1.70.0 (2026-09-16)

### Features

- Show PDN delivery proof photos on Cainiao parcels
  ([`b57d32c`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/b57d32c1b42c858edaaa85cc6114b3b1735ed638))


## v1.69.0 (2026-09-13)

### Features

- Add inline label editing on the packages page
  ([`b9e4b73`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/b9e4b73998e2e704819f14815a7f458cab26fd12))


## v1.68.1 (2026-09-13)

### Bug Fixes

- Fetch tracking data immediately when a package is added manually
  ([`49b1c16`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/49b1c16103d1608a7350ae51f6d7582528073aad))


## v1.68.0 (2026-09-13)

### Features

- Add Cainiao carrier for AliExpress and China-origin parcels
  ([`76d257c`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/76d257ce4292919979911cf7a2f6f4378728d66d))


## v1.67.0 (2026-09-08)

### Features

- Daily garbage collector for dead and aged package rows
  ([`fa26bd9`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/fa26bd900cb0b2ffb5ddc9b11640b6ea09d36a3e))


## v1.66.3 (2026-09-08)

### Bug Fixes

- Stop stuck-unknown and duplicate account packages lingering as active
  ([`3d1cd9a`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/3d1cd9ab04a5c9043b66beb143a907ff052cca31))


## v1.66.2 (2026-08-31)

### Bug Fixes

- Close hanging sync tabs/windows after a timeout
  ([`d820f52`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/d820f5202eadcf37f173b0f7c8467c0e9924e8e4))


## v1.66.1 (2026-08-31)

### Bug Fixes

- Pin semantic-release and make release deploy set the image tag
  ([`ce65365`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/ce6536503445939ed0482f3fa85569c1f077501a))


## v1.66.0 (2026-08-31)

### Bug Fixes

- Correct DPD tracking URL and require postal code for DPD parcels
  ([`673dff3`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/673dff34ce326c77facc20784d78def4c7767ccb))

- Vapid-public-key endpoint should not require auth
  ([`b6b694c`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/b6b694cc75f2c7a15beaeb33c53f63c20c254ee6))

### Features

- Add in-app install button
  ([`653b837`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/653b83718d182718cccdf898b3c61f7301a4285a))

- Add web push notifications
  ([`5860922`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/5860922fb27baf393990320917a4103231634f03))


## v1.65.2 (2026-08-21)

### Bug Fixes

- **gls**: Replace retired public tracking link with current one
  ([`b474ae3`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/b474ae3bb7766380baf6f03e9475c5d967bb9a36))


## v1.65.1 (2026-08-19)

### Bug Fixes

- **packages**: Make manual "mark delivered" survive the next sync
  ([`7388efd`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/7388efd534f3f2d356a34d5052b4efc9df4b2719))


## v1.65.0 (2026-08-19)

### Features

- **packages**: Add manual "mark delivered" action with confirmation
  ([`a37ab45`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a37ab4574c89eb1da9e48dd63b239eb6ee307a00))


## v1.64.5 (2026-08-19)

### Bug Fixes

- **amazon**: Trigger release for orders-page pagination fix
  ([`0d640ba`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/0d640baf9ca6d5cba961ab75524dc01c718507a7))


## v1.64.4 (2026-07-26)

### Bug Fixes

- **ci**: Route CI notification script through Apprise instead of direct Telegram API
  ([`069f65d`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/069f65d8b6ccf3f4d05828ccf834a6508eaa1deb))


## v1.64.3 (2026-07-26)

### Bug Fixes

- **notifications**: Route Telegram alerts through Apprise instead of direct API
  ([`6ad57aa`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/6ad57aa555f62c28dba5d5462322ab1c0a5ca5c7))


## v1.64.2 (2026-07-24)

### Bug Fixes

- **amazon**: Correct Tracking-id label regex, normalize tracking numbers server-side
  ([`bcf5926`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/bcf5926aea3f9a4d8c5f6cc86c3b64186249bec7))


## v1.64.1 (2026-07-23)

### Bug Fixes

- **postnl**: Preserve label when detail payload overwrites graphql result
  ([`3cd25e1`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/3cd25e1ea6d33b2f0a3340ee7ca29960a52366d2))


## v1.64.0 (2026-07-23)

### Features

- **postnl**: Map shipment title to label, backfill on existing packages
  ([`1a44f78`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/1a44f786a2e055c056fd97d1be6350005e73ec3e))


## v1.63.3 (2026-07-23)

### Bug Fixes

- **scheduler**: Re-probe stale packages every 24h instead of skipping forever
  ([`a619388`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a6193887d6276dd691191be3f1cdb39feffcc7b8))


## v1.63.2 (2026-07-13)

### Bug Fixes

- **ui**: Allow selecting tracking number (parent had user-select:none)
  ([`d094637`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/d0946379873edd4a18d77b3af7fdee66a23f3563))


## v1.63.1 (2026-07-11)

### Bug Fixes

- **dhl**: Detect returned-to-sender parcels; card toggle ignores text selection
  ([`88cda5e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/88cda5e2ba92c9d178353752ad7525909f20ef15))


## v1.63.0 (2026-07-11)

### Features

- **ups**: Browser scrape fallback + register Amazon UPS shipments
  ([`9910367`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/9910367cc922ddd1adb3d9f8f34d1ae72b2e1a9a))


## v1.62.0 (2026-07-11)

### Bug Fixes

- **carriers**: Correct stuck/incorrect active tracking statuses
  ([`6020221`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/6020221ad1b622b7dd2cc8df4c1db5e827217d39))

### Chores

- Update scheduled tasks lock
  ([`62fb008`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/62fb00842ea3a40db439bc21978edefa2182f5fb))

### Features

- **carriers**: Add UPS via official Track API
  ([`af6adab`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/af6adab81ce9dff2d71160ae545141476d3811d7))


## v1.61.0 (2026-07-04)

### Features

- **alerts**: Surface Cloudflare challenge via DWMP notification + Telegram
  ([`645e56e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/645e56ed4ce7496d262c853f6924806f0c841ecc))


## v1.60.1 (2026-06-25)

### Bug Fixes

- **extension**: Detect new Cloudflare 'performing security verification' challenge page
  ([`c7c7efa`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/c7c7efa84c3b4944eb6fd4ae2ae728543a41354e))


## v1.60.0 (2026-06-25)

### Bug Fixes

- **dragonfly**: Remap status 300/301 to OUT_FOR_DELIVERY
  ([`28504f2`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/28504f217fdcdca97096cef6dc9c39a00260b193))

- **lint**: Remove unused pytest import and sort imports in dragonfly_test
  ([`11009c0`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/11009c08bb5c2654464aec2f66a6f529be72c6c3))

### Features

- **amazon**: Populate label from product title + dedup superseded order-id packages
  ([`c625282`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/c625282cd837d98ec56fc4dd78038c514179ded9))


## v1.59.0 (2026-06-25)

### Features

- **extension**: Handle Cloudflare challenge automatically
  ([`97cfa19`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/97cfa19b9db58ed7a7b4942f04ef04627eca0732))


## v1.58.0 (2026-06-25)

### Bug Fixes

- **lint**: Fix ruff import order and line-length in amazon_test
  ([`f5f66d9`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/f5f66d9ec723a3df335041c53cc2556109e15d82))

### Continuous Integration

- Add k8s self-hosted deploy job
  ([`479a1a3`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/479a1a353ea178e8218a34c60226be6f61d08f39))

### Features

- **amazon**: Support multi-shipment orders + Dragonfly carrier tracking
  ([`0cbcb2f`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/0cbcb2fc97684dd9c0495bac89759277b6ff0bd9))

### Testing

- **postnl**: Inject clock into PostNL so lookback cutoff is time-stable
  ([`72b73b0`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/72b73b096b92b13fe3923fb10afe99289f7d1bf4))


## v1.57.0 (2026-06-02)

### Bug Fixes

- **ts**: Remove notifications import from index.ts, delete notifications test
  ([`1c532ec`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/1c532ec4a0d5ebc13af7ea6cea779e2e763961b8))

### Features

- **dhl**: Parse IntervalIndication timeframe as delivery window
  ([`a24b956`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a24b95667fd8b96e58b9bb95caf55ba30251a8ee))


## v1.56.13 (2026-06-02)

### Bug Fixes

- **sync**: Preserve status when carrier sync returns UNKNOWN
  ([`72daa0b`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/72daa0bc1389333fd07b0c33a8ef616b8f9b2d70))


## v1.56.12 (2026-05-30)

### Bug Fixes

- **dhl**: Use correct consumer track-trace URL path
  ([`a2212d6`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a2212d6b6080ccda6a0923fb03dd18c5bb9de691))


## v1.56.11 (2026-05-27)

### Bug Fixes

- **sync**: Open popup window focused so RAF fires in KasmVNC
  ([`d5e4ec2`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/d5e4ec29ef54c2708e544d243b8af0ee71c375a8))

### Testing

- **postnl**: Update stale dates past 30-day lookback cutoff
  ([`0cac40f`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/0cac40f6c35ffb3a1fa2632847b6820b48f7f763))


## v1.56.10 (2026-05-17)

### Bug Fixes

- **postnl**: Fallback to direct login.postnl.nl if triggerlogin redirect stalls
  ([`bc19136`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/bc19136787d41d2aba09bc8e7f266228aff8fa20))


## v1.56.9 (2026-05-17)

### Bug Fixes

- **sync**: Manual trigger bypasses dedup guard
  ([`622775a`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/622775adc7ecdac59151444e5d100d85e5ec0772))


## v1.56.8 (2026-05-17)

### Bug Fixes

- **sync**: Return ok when dedup guard skips instead of stale failure result
  ([`64410d9`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/64410d9d8db4f4e4cdcf16c44f657fb5dcf7dede))


## v1.56.7 (2026-05-17)

### Bug Fixes

- **postnl**: Preserve CDC session to enable silent SSO via triggerlogin
  ([`913232e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/913232ec1d179ff1a14b8eaf31e6142be08f6a98))

### Testing

- **carriers**: Exempt postnl from CARRIER_AUTH_CLEAR coverage check
  ([`4875436`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/4875436daca416dc5edd3adf9c9256fbb0130894))


## v1.56.6 (2026-05-17)

### Bug Fixes

- **postnl**: Improve login detection and preserve Akamai cookies
  ([`7281312`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/728131243610cc438041993bc17c07d359848abe))

### Chores

- Regenerate package-lock.json with Node 22 / npm 10
  ([`6c0a4c2`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/6c0a4c258babc7e4c10f45f5e0ae903d6d36dd8b))

- Remove ws devDependency (unused after test script rewrite)
  ([`b06cf45`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/b06cf45a05bb920a538f7504d774b85b7e6703cd))

- **dev**: Add Playwright PostNL sync test script
  ([`46df754`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/46df754eed75f6c6fc453bc761c258ee408d23e1))


## v1.56.5 (2026-05-17)

### Bug Fixes

- **postnl**: Use unfocused popup window to allow Akamai RAF fingerprinting
  ([`24f4905`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/24f4905a5ef5ca0351d097da1d9df6479a589d85))


## v1.56.4 (2026-05-17)

### Bug Fixes

- **postnl**: Bypass Akamai by navigating directly to login.postnl.nl
  ([`ec6c4f8`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/ec6c4f840ae2cc6563e761183d96f57fd5747917))


## v1.56.3 (2026-05-17)

### Bug Fixes

- **postnl**: Skip sync if another instance synced recently
  ([`1ca9a89`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/1ca9a8998b3283f11a6753359117d3c1bb5651a6))

### Testing

- **amazon**: Use relative dates in order-page fixture to prevent staleness
  ([`155979d`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/155979da092057630be2a86f289923a92ce94acd))


## v1.56.2 (2026-05-17)

### Bug Fixes

- **postnl**: Fix silent sync failures and Akamai cookie wipe
  ([`ea8e44e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/ea8e44e63d0028f90d2dbe88ab5c52c9752a26bb))

### Testing

- **amazon**: Update stale fixture dates in test_parse_orders_page_in_transit
  ([`53c5487`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/53c548733db7c896609f95fd79348511da568a7e))


## v1.56.1 (2026-05-13)

### Bug Fixes

- **push**: Fix SW scope so background push subscriptions actually register
  ([`2190270`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/2190270ac5f30effd99a9fcf17bacbd28d6fd0b3))


## v1.56.0 (2026-05-12)

### Features

- **logs**: SSE stream endpoint and since param on REST API
  ([`0be5ee1`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/0be5ee19c33cff1ff7ae655d7b2a4ab9e615a638))


## v1.55.1 (2026-05-12)

### Bug Fixes

- **extension**: Remove DHL browser sync, add PostNL token storage diagnostic
  ([`35f1ef0`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/35f1ef0e8e1aae6f47ddde484390908f93a655bb))

- **extension**: Remove DHL from URL carrier map and dead tests
  ([`54fb0b7`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/54fb0b73af1d8baebb46910755114568dcd48e6d))


## v1.55.0 (2026-05-12)

### Features

- **logs**: Write server-side scheduler logs to /logs endpoint
  ([`37a403a`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/37a403a7cb32cbd1fbcc9a2f1df16912ca84172b))


## v1.54.0 (2026-05-12)

### Features

- **scheduler**: Skip stale packages — delivered >14d or 5 consecutive failures
  ([`6488d18`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/6488d183a7237af0e7ca027e86613f3612acb578))


## v1.53.0 (2026-05-12)

### Features

- **sync**: Add transient error taxonomy and retry resilience
  ([`99dcf4a`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/99dcf4a454111b98f6a3a5b41fdb39104f30ec4b))


## v1.52.3 (2026-05-12)

### Bug Fixes

- **logs**: Redirect to /logs after clearing instead of returning blank page
  ([`e432944`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e432944abac1794edfbf33bde16f5c9689ccd402))


## v1.52.2 (2026-05-12)

### Bug Fixes

- **login**: Fix PostNL triggerlogin detection and DHL credential retrieval
  ([`d435003`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/d435003c6cd7bd999b14611b2232765a64ac327c))


## v1.52.1 (2026-05-12)

### Bug Fixes

- **logs**: Prevent black-page flash on auto-refresh by targeting inner container
  ([`c7b6511`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/c7b6511567fe040281f5c78e90825e30f30c313d))


## v1.52.0 (2026-05-12)

### Features

- **logging**: Add extension logging system with server-side log viewer
  ([`b5dec91`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/b5dec9140003d900d4a32c61237669d1f82ff6fa))


## v1.51.4 (2026-05-12)

### Bug Fixes

- **postnl**: Wait for CDC form to render before filling login fields
  ([`1584c92`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/1584c92954008915b5c7c7e44c768b3ad83dc0ce))


## v1.51.3 (2026-05-11)

### Bug Fixes

- **pwa**: Show install-to-home-screen nudge when Notification API is absent on iOS
  ([`97711da`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/97711dacb737ae6701939030db33fda39a5d67b5))


## v1.51.2 (2026-05-11)

### Bug Fixes

- **pwa**: Show notification banner regardless of PushManager availability
  ([`472d3a9`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/472d3a9768a09674953204f5e022387ab6f74c2b))


## v1.51.1 (2026-05-11)

### Bug Fixes

- **pwa**: Show opt-in banner instead of auto-prompting for push permission
  ([`200658e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/200658ea43139641ab3697f1e64c75ca523fda33))


## v1.51.0 (2026-05-11)

### Bug Fixes

- **postnl**: Target Capture email field by id instead of positional selector
  ([`e4ff820`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e4ff8206b0c54bf06f05af30d3fda9ee5e0f9621))

- **pwa**: Cast Uint8Array to ArrayBuffer for pushManager.subscribe typecheck
  ([`c67caee`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/c67caee3625b7802318d007bfaa7c36806031e1a))

- **tests**: Compute date dynamically in eta display test; widen lookback in delivered test
  ([`1e9265c`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/1e9265c71f6896a9f59ae9a4baef15191b347cda))

### Documentation

- Add web push notifications design spec
  ([`eb59ec9`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/eb59ec9cd12615f6d0fb09484fc068496381a667))

- Add web push notifications implementation plan
  ([`6a099bd`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/6a099bd6aaf9fddc0e55215d0bad798dc70140d7))

### Features

- **db**: Add push_subscriptions table and repository methods
  ([`9142c97`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/9142c9770b657c662868439885062dd0d31eb427))

- **push**: Add /push/vapid-public-key, /push/subscribe, /push/unsubscribe routes
  ([`3fadd01`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/3fadd01f6a5f1ee2d42ba896dc8ccd858de3298b))

- **push**: Add VAPID env vars to k8s deployment
  ([`dc753e3`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/dc753e312fa1d8b31c70d38012323cbade7d1169))

- **push**: Add WebPushNotifier service with pywebpush
  ([`f601dd9`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/f601dd9877282a5b510b3e40fb07b4e2afe39df4))

- **push**: Wire WebPushNotifier into TrackingService
  ([`4575565`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/4575565537fe3d9530b2d4dfaf1269787d9f5d29))

- **pwa**: Add manifest.json and service worker with push notification support
  ([`4397ecd`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/4397ecd41ef8fde23783c710cbd292853070e202))

- **pwa**: Subscribe to Web Push after notification permission granted
  ([`bd142af`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/bd142af804e08eaa93cfdd6fad1bf971fa7e2325))

### Refactoring

- **tests**: Use repo fixture in push subscription tests
  ([`672b1d1`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/672b1d1b62067436d97a280265638cc415de62ad))


## v1.50.5 (2026-05-05)

### Bug Fixes

- Skip waitForTabLoad on caller-supplied tab (already loaded)
  ([`03b6d0b`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/03b6d0bb45bad2e83632952f3789549f198a6363))


## v1.50.4 (2026-05-05)

### Bug Fixes

- Sync-current-tab dispatches per-carrier via syncCarrierViaTab
  ([`8516657`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/8516657488396e398fffdc2632dfca9a4cec12ea))

### Documentation

- Add Trunkrs carrier section, Telegram env vars, and PWA install instructions
  ([`319b7f7`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/319b7f7880c66f0856dba8959f04911e262044f2))

### Refactoring

- Collapse EXTENSION_TOKEN into BROWSER_PAYLOAD, drop PATCH-token surface
  ([`8975120`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/897512052231928f11c04a8ccfc11b6af0c2b644))

- Drop unused POST /accounts/{id}/sync route and syncAccount api.js export
  ([`7a36bb6`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/7a36bb6610bae9ef42f7cea5c85300cfc4ceabaf))

- Fix stale comment in routes_test after sync route removal
  ([`3ad49b8`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/3ad49b8ef653d8d46ec3fd660e86a84684d527dd))

- Fix stale comments after EXTENSION_TOKEN removal
  ([`6066d99`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/6066d993ad63edc30c0b8d421e508fa1ab6fb1e8))

- Remove unused OAuth surface (routes, service methods, base class)
  ([`c343f33`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/c343f3397b4dd6f8bb2f9d49e23493ff8c97c269))


## v1.50.3 (2026-05-04)

### Bug Fixes

- **notifications**: Persist last-seen count in localStorage to suppress repeat notifications on PWA
  reopen
  ([`e2fc31a`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e2fc31a70f65f6b9db5999008efb7e12dbe64e97))

- **trunkrs**: Convert delivery window to local timezone
  ([`80a4f99`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/80a4f99e13c45af693df9f6d86fa4eaa6b401450))


## v1.50.2 (2026-05-04)

### Bug Fixes

- **trunkrs**: Parse sender and delivery window from __NEXT_DATA__, drop internal audit log events
  ([`38f0366`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/38f03667fd0bbf256118ab49e7e2735b9d999bad))


## v1.50.1 (2026-05-04)

### Bug Fixes

- **carriers**: Correct Trunkrs and DPD tracking URL templates, set tracking_url on Trunkrs result
  ([`e316c99`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e316c9994a1d82cfb618d418b527992e76e075e6))

### Chores

- **dev**: Add tracked git hooks mirroring CI checks
  ([`bdbf719`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/bdbf719c9493ce684ca81f0f289405cb79fa4ab4))


## v1.50.0 (2026-05-04)

### Bug Fixes

- **carriers**: Remove unused pytest import, fix import order in tracking_urls_test
  ([`82bea9c`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/82bea9c87c48b2ea65fdc68d0cdab635538ecb6b))

### Chores

- **docs**: Add implementation plan for tracking URLs and login links
  ([`03cd217`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/03cd21719476c9269ba0d0ed76273ec3578461c8))

### Features

- **carriers**: Add public_tracking_url fallback template helper
  ([`fbcdd7a`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/fbcdd7a220f3f2d603ee0ba92c201fb4cc7c2d11))

- **extension**: Add Login link per account in popup for manual auth before sync
  ([`8889a2d`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/8889a2dbee2bc44816457b1c097b145875db826b))

- **ui**: Show tracking-page link (↗) on every package card header
  ([`8f7a980`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/8f7a9806808db6ae782dbc4b514cb586fa206bda))

- **views**: Expose effective_tracking_url in _enrich_package
  ([`5f11656`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/5f116561d5a68b45a88ec09ca18d635dcff19016))


## v1.49.0 (2026-05-04)

### Bug Fixes

- **amazon**: Use _parse_order_card directly to avoid lookback cutoff in test
  ([`6434491`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/6434491c5c257b3dccd82a0c34927c1fefca156a))

### Features

- **carriers**: Add Trunkrs tracking support
  ([`90970d2`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/90970d2f8f7c1ea9c3734c7a050edcd5caa66e64))


## v1.48.0 (2026-04-29)

### Bug Fixes

- **extension**: Always open fresh tab for carriers with auto-login
  ([`5d54d17`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/5d54d1716fda3b70bb8113f3649883ab029ccda2))

### Features

- **postnl**: Show delivery window in main card view
  ([`7a9c914`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/7a9c91428818f2a9bed5127f59abbc45ec72d410))


## v1.47.6 (2026-04-29)

### Bug Fixes

- **postnl**: Handle two-step login form and preserve login.postnl.nl localStorage
  ([`410f21c`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/410f21cf91943ffeeabd3485a079d1e90e51a62b))


## v1.47.5 (2026-04-29)

### Bug Fixes

- **postnl**: Handle delayed login redirect inside token reading loop
  ([`e10ea3f`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e10ea3fde8a6fb9c9f23c02b56340b77a0d4dbae))


## v1.47.4 (2026-04-29)

### Bug Fixes

- **postnl**: Read session token before navigating to parcels page, restore localStorage clear
  ([`1dc2d5e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/1dc2d5effa41b7d8035deab3452c68b64c2a364b))


## v1.47.3 (2026-04-29)

### Bug Fixes

- **extension**: Drop localStorage clear and extend PostNL token deadline to 30s
  ([`e67f832`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e67f832919be9583a30ad890f5c97fa145362ba5))


## v1.47.2 (2026-04-29)

### Bug Fixes

- **extension**: Remove invalid sessionStorage key from browsingData.remove
  ([`b85ba60`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/b85ba602074476968f337ab352d9ab09926ff8a3))


## v1.47.1 (2026-04-29)

### Bug Fixes

- **extension**: Move pre-login site data clear inside try/catch
  ([`35a82bc`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/35a82bc47bf79a5bf1dbabb678f0b9e112955fa8))


## v1.47.0 (2026-04-29)

### Features

- **extension**: Clear carrier site data before every login sync
  ([`125fb7e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/125fb7e67c2a2330792e283b1c044e2f1a2b18f9))


## v1.46.3 (2026-04-21)

### Bug Fixes

- **accounts**: Preserve stored credentials when editing without a password
  ([`55b98a6`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/55b98a6702c0218b5274c82a7b403b342c8eb837))


## v1.46.2 (2026-04-21)

### Bug Fixes

- **ci**: Sort PostNL test imports
  ([`e17c4f6`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e17c4f6c33f3b4d9cba9d8a0023486585934f644))

- **postnl**: Sync browser-fetched tracking timelines
  ([`a41f9d9`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a41f9d9d61b22c2724d7e7a8a638fdb8bcf57d8d))


## v1.46.1 (2026-04-21)

### Bug Fixes

- **postnl**: Add AuthType.EXTENSION_TOKEN so sync_account actually fetches shipments
  ([`dc57426`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/dc574266361abf772d2a4358fda88e63e985f2b0))


## v1.46.0 (2026-04-21)

### Features

- Telegram notifications + postnl browser_push auth
  ([`533f9b4`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/533f9b4ee255ec500878ba81ee9b1f41abb8d4da))


## v1.45.2 (2026-04-20)

### Bug Fixes

- **postnl**: Wait for jouw.postnl.nl origin before reading sessionStorage
  ([`df0fa28`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/df0fa2842c9e9b5a446f4cd35ba0a27a523d4676))


## v1.45.1 (2026-04-20)

### Bug Fixes

- **postnl**: Poll sessionStorage until token is ready after login
  ([`0b235c1`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/0b235c149dc4b1d620d9b3c9864a6ac7f3a0149f))


## v1.45.0 (2026-04-20)

### Features

- **postnl**: Auto-login via extension with token extraction
  ([`84a118f`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/84a118fa127082d34ad82a73d6205fc541d887d5))


## v1.44.3 (2026-04-17)

### Bug Fixes

- **extension**: Clear DPD site data and retry on carrier error page
  ([`65d1bfc`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/65d1bfcfee1b38b53fa7edaef8f46b9edb354de1))


## v1.44.2 (2026-04-17)

### Bug Fixes

- **accounts**: Format last_synced with timezone-aware display
  ([`679a8fb`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/679a8fb2513564fdb11159418ad258bc4bc6162d))


## v1.44.1 (2026-04-16)

### Bug Fixes

- **ui**: Include account_last_synced in list_packages query
  ([`c81aef5`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/c81aef54d6299dd151f003abb68db59607e94004))


## v1.44.0 (2026-04-16)

### Features

- **ui**: Show account last synced time on package card
  ([`ea8a42e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/ea8a42e3be3b276dedf3b1a56ed5d93548f6a0f1))


## v1.43.1 (2026-04-16)

### Bug Fixes

- **ui**: Prevent infinite HTMX loop on expanded card
  ([`28d4408`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/28d4408eb46a90ced770439cff8b539cfa5ba6e4))


## v1.43.0 (2026-04-16)

### Features

- **ui**: Lazy-load package card from DB on expand, hide refresh for browser-push carriers
  ([`27d610b`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/27d610bd1fdb5fdb13b73bc5ffbad698e5bafa37))


## v1.42.0 (2026-04-16)

### Features

- **dpd**: Parse real DOM structure for timeline events, sender, and postal code
  ([`d413ae3`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/d413ae33df8a88b75826abcfe4b804017ffd4fba))

### Testing

- Add coverage for duplicate event constraint and API error fallback
  ([`c5f11ac`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/c5f11ac789be25a67ecaac0e1f011edc66348199))


## v1.41.5 (2026-04-16)

### Bug Fixes

- **storage**: Handle duplicate event constraint with INSERT OR IGNORE
  ([`497befd`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/497befd316e4c1125201b6b9a2505cfe35584e3d))


## v1.41.4 (2026-04-16)

### Bug Fixes

- **extension**: Show status code when server returns non-JSON error
  ([`c15fcf3`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/c15fcf30183214d2cb7bc87ceb542474808ddd70))


## v1.41.3 (2026-04-16)

### Bug Fixes

- **dpd**: Detect error and guest pages instead of silently returning empty results
  ([`76de39d`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/76de39dd82ab6345147ca06fb2026a063dd95a83))


## v1.41.2 (2026-04-16)

### Bug Fixes

- **timeline**: Deduplicate events from dateless carrier syncs
  ([`75cfca1`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/75cfca1bf609bf9e30122f4ce3d30c1108eae07a))


## v1.41.1 (2026-04-15)

### Bug Fixes

- **extension**: Handle Amazon's new /ax/claim login flow
  ([`363ff99`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/363ff99ddd8e5a8fae7d725d8ce896c1e227c754))


## v1.41.0 (2026-04-15)

### Features

- **mockups**: Generate gh-pages mockups from real templates
  ([`57d5c3d`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/57d5c3d1a567d11301e11b138f1762cc01024a56))

- **ui**: Redesign notification card + add dwmp.testing fixture store
  ([`2e74e43`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/2e74e4362b6e4ae43311cf75bb1e37d06ce754d6))

### Refactoring

- **carriers**: Amazon + dpd are extension-only now
  ([`f94459f`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/f94459f4d631792ead106c5d1ca0790adfeb3c7d))


## v1.40.1 (2026-04-15)

### Bug Fixes

- **extension**: Handle all Amazon login variants (combined/split/password-only)
  ([`977d962`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/977d962e893e7ff961c0df70bbcdc62c387acd31))


## v1.40.0 (2026-04-15)

### Features

- **extension**: Always route sync via login URL + add update check button
  ([`822a2eb`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/822a2eb0a15f4e3c8c798b6fb2b08a172060b6bf))


## v1.39.6 (2026-04-15)

### Bug Fixes

- **extension**: Trigger DPD Keycloak login by using /incoming + DOM detection
  ([`ec0ed96`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/ec0ed969eb813d6a2b94509b7441abf3a1ed18de))


## v1.39.5 (2026-04-15)

### Bug Fixes

- **accounts**: Persist edits without re-validating; auto-login Amazon via extension
  ([`0000e35`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/0000e3534c3db36b84f75435af7ba84510b246b8))


## v1.39.4 (2026-04-15)

### Bug Fixes

- **k8s**: Use Recreate strategy to avoid RWO deadlock on rollout
  ([`e42fa08`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e42fa08f9c0613cfb894c2bd2fcd25cb362dcf1b))


## v1.39.3 (2026-04-15)

### Bug Fixes

- **accounts**: Save settings without re-validating when credentials unchanged
  ([`056f4c6`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/056f4c61621763aaa4458d4224c0d1a51475dbf5))


## v1.39.2 (2026-04-15)

### Bug Fixes

- **accounts**: Enable Save button in edit mode without requiring re-test
  ([`50132d3`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/50132d39ffa1a1a3d4473d49ad885a583fdfa458))


## v1.39.1 (2026-04-15)

### Bug Fixes

- **notifications**: Show full auth failure message instead of truncating
  ([`fc945c5`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/fc945c5020e3beb6a0d1b0f872070fa945a20168))


## v1.39.0 (2026-04-15)

### Features

- **accounts**: Add sync enabled/disabled toggle per account
  ([`8bfb5f7`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/8bfb5f7df422cacfa0b687744581395e66167f8f))


## v1.38.0 (2026-04-15)

### Bug Fixes

- **ci**: Remove unused variable in scheduler test
  ([`b31d68f`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/b31d68f08ecfde7fe1ec5f20d4d9d88cf93e26cd))

### Continuous Integration

- Auto-update gh-pages version badge on release
  ([`d577241`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/d577241b9f24602c4d345fc29729dfa327e1d7bc))

### Features

- **notifications**: Deduplicate auth failures, fix text truncation, add drawer UI
  ([`2e92e48`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/2e92e489fe503b4168899af6e5e44736ea47a626))


## v1.37.1 (2026-04-14)

### Bug Fixes

- **ci**: Preserve gh-pages content when updating extension manifest
  ([`b36aa33`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/b36aa336e375e2ea18865827952d7df78c1d4089))


## v1.37.0 (2026-04-14)

### Features

- Add GitHub Pages website links to footer, README, and extension
  ([`fd98619`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/fd986192e3d648df798858114f3b42b1842d5134))


## v1.36.0 (2026-04-14)

### Features

- **dpd**: Add credentials endpoint for Chrome extension auto-login
  ([`2e96374`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/2e96374175de149ecab56e6ed9cc5bd57cf3af6d))


## v1.35.0 (2026-04-14)

### Bug Fixes

- Wrap OPEN_PATHS to satisfy line length lint
  ([`3fc8245`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/3fc82456c97d3b188dee9a75bd818cc7c72bdec9))

### Features

- **dpd**: Add credentials login and Chrome extension auto-update
  ([`f7affd7`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/f7affd70f65548112f9b24318f459e2d43c900ce))


## v1.34.0 (2026-04-14)

### Bug Fixes

- Regenerate lockfile with node 22 for crx3 emnapi deps
  ([`5a843ba`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/5a843ba44476d8ff68c851f95ec7c7282469747e))

- Regenerate package-lock.json for crx3 dependency
  ([`2e75978`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/2e75978e179f939d6aa6f01caae09558496259e8))

### Features

- **chrome-extension**: Add .crx build to release pipeline
  ([`96a7d87`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/96a7d87252b7512fb7e920b43a2435711b48f1d7))


## v1.33.1 (2026-04-14)

### Bug Fixes

- **release**: Use $NEW_VERSION env var in build_command, remove broken --no-vcs-release flow
  ([`ad6dd7b`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/ad6dd7bd1adf5fe328cc0bc36a1592b41ef01d10))


## v1.33.0 (2026-04-14)

### Documentation

- **readme**: Rewrite Amazon section around browser-push, update universal bookmarklet references
  ([`473d5c9`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/473d5c938609ec1e2e83b5d0f395fae72577306c))

### Features

- **chrome-extension**: Add Chrome extension for browser-push sync and auto-sync
  ([`0a066d2`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/0a066d263f564951bd4b5cd1da9d71b220f40698))


## v1.32.0 (2026-04-14)

### Features

- **browser-push**: Universal bookmarklet that auto-detects carrier site
  ([`f663195`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/f663195651b2cd346583867ce2afcae378ce5ae5))


## v1.31.6 (2026-04-14)

### Bug Fixes

- **amazon**: Always emit status event even when status text has no date
  ([`462a8fc`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/462a8fcc5062db61b402a3785868408149fccb21))


## v1.31.5 (2026-04-14)

### Bug Fixes

- **amazon**: Preserve credentials on cookie update, enrich timeline via share tracker
  ([`8f74e4a`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/8f74e4a904591cb055708482092e4363641e560a))


## v1.31.4 (2026-04-14)

### Bug Fixes

- **tracking**: Persist estimated_delivery from carriers to database
  ([`6c9cdc5`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/6c9cdc537f52ba5967d2f6b43e586acc85cc173a))

### Documentation

- **readme**: Comprehensive update for all session changes
  ([`4f36258`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/4f36258636845fe43316d439d876ce71aae6234d))


## v1.31.3 (2026-04-14)

### Bug Fixes

- **dpd**: PostMessage relay for bookmarklet — survives Cloudflare on both ends
  ([`cfb6dbb`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/cfb6dbb9797a695937e99ea3a7296fba6e8ca674))


## v1.31.2 (2026-04-14)

### Bug Fixes

- **dpd**: Use form POST for bookmarklet to bypass Cloudflare CORS block
  ([`3ec429a`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/3ec429a96bac911b1bfe3282f5ea6c7f3daaf4ee))


## v1.31.1 (2026-04-14)

### Bug Fixes

- **dpd**: Modal for browser-sync bookmarklet + fix bookmarklet origin URL
  ([`6e438f6`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/6e438f6033d185ea25c49a9125c2533f0e982710))


## v1.31.0 (2026-04-14)

### Features

- **dpd**: Browser-push sync via bookmarklet — bypasses Cloudflare entirely
  ([`487d7a0`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/487d7a00c3e27e00a4bf0cc2b5b577f0ea36974d))


## v1.30.1 (2026-04-14)

### Bug Fixes

- **browser**: Two-pass cookie replay — earn own cf_clearance, then inject session
  ([`a49b1c3`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a49b1c394beab212a6658e3f7ce4271c7eb5bd0e))


## v1.30.0 (2026-04-14)

### Features

- **notifications**: Rich browser push with carrier, status, and description
  ([`9a23bc3`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/9a23bc31b02dc6f231b02c7b1c9265fba4c38eda))


## v1.29.2 (2026-04-14)

### Bug Fixes

- **amazon,dpd,ui**: Require Cookie-Editor for httpOnly cookies, fix meta tag
  ([`ec1d57b`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/ec1d57b56fd96a758781a4058167ff04b3ff1246))


## v1.29.1 (2026-04-14)

### Bug Fixes

- **ui**: Skip DHL tracking descriptions when extracting sender name
  ([`98f65ae`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/98f65aea0b5eabf5ed6a7393bd162f23d796f50f))


## v1.29.0 (2026-04-14)

### Features

- **ui**: Click-to-copy JS snippets and console cookie export
  ([`d6bb180`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/d6bb18079ddfb5788d3e0f2b9624093202b61f73))


## v1.28.0 (2026-04-14)

### Features

- **notifications**: Include event description in status-change notifications
  ([`5f901cf`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/5f901cf3730234d4c04fc59c264851c9541809de))


## v1.27.0 (2026-04-14)

### Features

- **amazon**: Cookies fallback when bot detection blocks Playwright login
  ([`6dec688`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/6dec688ba461b851311ee0003c1b48e5cf05a43c))


## v1.26.0 (2026-04-14)

### Features

- **accounts**: Add postal_code field so account-synced packages get public tracking
  ([`611fb2f`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/611fb2f3b954f6c57d124647820a58d298c50fec))


## v1.25.0 (2026-04-14)

### Features

- **dhl**: Rich event timeline via DHL Unified Tracking API with Playwright fallback
  ([`33efabb`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/33efabb6cab75417dcc04466e111bb09c240da68))


## v1.24.0 (2026-04-14)

### Features

- **ui**: Collapsible Details section and Delete button on package cards
  ([`fb2142d`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/fb2142d6e9c541921bf2329265eefb1ae5a747ed))


## v1.23.0 (2026-04-14)

### Features

- **dpd**: Public tracking via postal-code verification (no login needed)
  ([`e784b51`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e784b518c35b11b20acdb8d9fbee24fc2d4c3399))


## v1.22.0 (2026-04-14)

### Features

- **dpd,ui**: Skip Playwright validation for DPD and add per-package refresh button
  ([`57a6bed`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/57a6bed921f11e46e3001d070998666cd920c1b9))


## v1.21.3 (2026-04-14)

### Bug Fixes

- **ui**: Target form with hx-indicator so overlay actually triggers
  ([`86b690b`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/86b690b88ffb9af1a1c6f63bf2eeec22a9e6c35a))


## v1.21.2 (2026-04-14)

### Bug Fixes

- **dpd**: Detect expired Keycloak session that degrades to guest mode
  ([`9989390`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/9989390a5dadbbe115d26e541b6e6b5109472f87))


## v1.21.1 (2026-04-13)

### Bug Fixes

- **browser**: Include page url, title, and body snippet on selector-miss
  ([`175d673`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/175d673f987c55ce78f3d98c25e09fe119441ee8))


## v1.21.0 (2026-04-13)

### Bug Fixes

- **amazon**: Handle password-only, MFA-entry, and consent-banner cases in login
  ([`119ccf5`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/119ccf5ce0098b344ff1da87fc184da117ee102f))

### Features

- **ui**: Blur-and-spinner loader overlay for long-running form actions
  ([`3b58ab7`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/3b58ab7da3749f0ecb02291a24a3f4cede8d59f4))


## v1.20.1 (2026-04-13)

### Bug Fixes

- **dhl,k8s**: Accept totp_secret kwarg on DHL.login and raise resource limits for playwright
  ([`9696b63`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/9696b6395fd06ab924d333d1e8444c63b2f5d1fc))

### Build System

- **release**: Keep kubernetes/deployment.yaml image tag in sync via semantic-release
  ([`49156bd`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/49156bd024e4ce6efc215f05866b8b8be3e0295c))

### Code Style

- **repo**: Wrap long INSERT INTO packages line under 120 cols
  ([`90fa678`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/90fa678d172e480b42f321c503741e891bec1e8d))

### Documentation

- **readme**: Document web UI, auth flow, notifications API, and missing env vars
  ([`5818561`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/5818561a6549d5cfcf78fc61241293603f4f9ea4))

### Refactoring

- **tracking**: Unify refresh loop so packages survive dropping off account lists
  ([`a8e79f0`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a8e79f0409aa51e5a0c42b81d162f7caebd550fa))


## v1.20.0 (2026-04-13)

### Features

- **packages**: Add track-a-package modal and hide GLS from accounts page
  ([`c21f51a`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/c21f51a63094647bc678605227470ad7ce79f63e))


## v1.19.0 (2026-04-13)

### Features

- **accounts**: Add edit-account flow with pre-filled form
  ([`f178f72`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/f178f72972cfe56602ce5dfa72bb79c368e73190))


## v1.18.0 (2026-04-13)

### Features

- **dpd**: Auto-refreshing cookies mode with stealth and real Chrome
  ([`8f34439`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/8f3443996b98430ac424907a5b6b4191665532dc))


## v1.17.3 (2026-04-13)

### Bug Fixes

- **ci**: Drop --auto from addon bump PR merge
  ([`125619d`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/125619dfb4eecfff4ab8475b5e29747ddb17ad19))


## v1.17.2 (2026-04-13)

### Bug Fixes

- **ui**: Enable Save button after successful test in add-account form
  ([`05dedc1`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/05dedc1c8dac01044a273a3d5a369599b39bb367))

### Continuous Integration

- Auto-open PR in addon repo on new dwmp release
  ([`499a73e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/499a73e90f8a883f893031f6fb334670b2453d7d))


## v1.17.1 (2026-04-13)

### Bug Fixes

- Don't break StaticFiles mount when ingress prefix is set
  ([`c71f69d`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/c71f69de686cdcfe0127ccb3292d9f8605bf028a))


## v1.17.0 (2026-04-13)

### Documentation

- Cross-reference HA addon and integration
  ([`a5403f7`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a5403f70c25482c795bdce4b0ee87fc519b50f08))

### Features

- **ui**: Easy-add account form on accounts page
  ([`17bb717`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/17bb717b5c34dad9d8f3554922dd27d9eea50df7))


## v1.16.0 (2026-04-13)

### Features

- Support HA ingress path prefix via X-Ingress-Path header
  ([`cde13c3`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/cde13c3dfae5916b163538e282c7e25c9873e9fd))


## v1.15.2 (2026-04-12)

### Bug Fixes

- **gls**: Remove unused sender variable
  ([`d0a07cb`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/d0a07cbdb38f2cb4c4d94c53e40fd65f742295cc))

- **gls**: Use correct apm.gls.nl API with postal code requirement
  ([`caddf03`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/caddf039f5717d509807b3dc1229c1eecb757a51))


## v1.15.1 (2026-04-12)

### Bug Fixes

- **ci**: Add retry mechanism for Docker push to GHCR
  ([`13c7398`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/13c7398506226cba55e249e4147516afd891d5ca))


## v1.15.0 (2026-04-12)

### Features

- **carriers**: Add GLS tracking support
  ([`85e807e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/85e807e5f43f6be8760af00287171de33340b9de))


## v1.14.6 (2026-04-12)

### Bug Fixes

- **ci**: Build Docker in release job to fix version mismatch
  ([`549c232`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/549c232cc1183f297cb1bcb7d2b0652e1f5c2683))


## v1.14.5 (2026-04-12)

### Bug Fixes

- **ci**: Stage uv.lock in build_command so it's included in release commit
  ([`286d99e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/286d99e1089071a95e924ddd04ba72aa76453f1d))


## v1.14.4 (2026-04-12)

### Bug Fixes

- **dwmp**: Resize icon to 256x256 for HA brands compatibility
  ([`169ed9b`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/169ed9b1fce22eb0947753492199748bcb03ae77))


## v1.14.3 (2026-04-12)

### Bug Fixes

- **ci**: Use build_command to sync uv.lock during release
  ([`62b93ed`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/62b93ed7b6be43c518fac46f7f9b6bb6e9db9a5f))


## v1.14.2 (2026-04-12)

### Bug Fixes

- **ci**: Configure git identity and force-push amended release commit
  ([`62f862f`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/62f862f045a861a5e6f9b4c9c8eebd99e7cda40c))


## v1.14.1 (2026-04-12)

### Bug Fixes

- **ci**: Sync uv.lock version during release to fix reported version
  ([`eeca44a`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/eeca44af8f8e1c7a8ccc39b4496652fafe7dd24c))


## v1.14.0 (2026-04-12)

### Features

- **api**: Add POST /api/v1/auth/token endpoint for machine-to-machine auth
  ([`e8392b0`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e8392b0f4008bbdacb9be5b8d4b9c6a995d6e323))


## v1.13.0 (2026-04-12)

### Features

- **ui**: Auto-reload page when new version is deployed
  ([`bfa4dbc`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/bfa4dbc249f32a0a696ca36422494039f97fd234))


## v1.12.4 (2026-04-12)

### Bug Fixes

- **ui**: Convert timestamps to configured TZ (default Europe/Amsterdam)
  ([`38c2114`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/38c21145b4a2ba3cb310ba785785095d4c764747))


## v1.12.3 (2026-04-12)

### Bug Fixes

- **ui**: Fixed-width carrier labels for alignment, each detail on its own line
  ([`89e6b91`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/89e6b91916be2c70ade469dd84d1ce559f1d71fb))


## v1.12.2 (2026-04-12)

### Bug Fixes

- **ui**: Move sender below tracking number, add first event date, align carrier labels
  ([`f51fb0b`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/f51fb0b860e9a37f74a3d3bd15dd751e9d0468f9))


## v1.12.1 (2026-04-12)

### Bug Fixes

- **docker**: Install project after copying src so version metadata is correct, move API link to
  footer
  ([`e475f06`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e475f062166da55af2dc4f011c5b67fad5fec948))


## v1.12.0 (2026-04-12)

### Features

- **ts**: Convert inline JS to TypeScript with Vitest tests, add ruff linting to CI
  ([`5ca85e8`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/5ca85e887bf1e743815273029ecb82f9ee41f51b))


## v1.11.0 (2026-04-12)

### Features

- **ui**: Add footer with GitHub repo and MadeBySteven links
  ([`a9fae11`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a9fae11decce9d2228d84918d1cd83d8d9fb8da1))


## v1.10.3 (2026-04-12)

### Bug Fixes

- **notifications**: Auto-mark all read on page visit, remove read buttons
  ([`2c03ce5`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/2c03ce52d24b63202a9fae6e1acfb061db7c309a))

### Documentation

- Add Amazon carrier setup and update API reference
  ([`acb030a`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/acb030a0fc844caaf1c63ca1d184f21293c92ca7))


## v1.10.2 (2026-04-12)

### Bug Fixes

- **ui**: Skip dates and status text in sender extraction, bold From: label
  ([`546c4ab`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/546c4aba407afbcf115e6d2a979b0d1ac9693562))


## v1.10.1 (2026-04-12)

### Bug Fixes

- **amazon**: Treat future-tense 'wordt bezorgd' as in-transit, sort packages by last event
  ([`a1b576f`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a1b576f74a7bacc81aaac9c626367f4b1cf5d7f8))


## v1.10.0 (2026-04-12)

### Features

- **amazon**: Automate login and sync with Playwright browser automation
  ([`35d7bda`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/35d7bdaae6c03351a390104c4cd10e6496c58b5d))


## v1.9.4 (2026-04-12)

### Bug Fixes

- **dpd**: Store sender name as PRE_TRANSIT event so 'from' line displays correctly
  ([`3ecb9fd`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/3ecb9fd850f8fb9daf342280594d76b16c842570))


## v1.9.3 (2026-04-12)

### Bug Fixes

- **amazon**: Use browser-captured HTML like DPD and fix UTF-8 encoding in Docker
  ([`4ac94ce`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/4ac94ceb11f659277723238ad937ca58d49e2410))


## v1.9.2 (2026-04-12)

### Bug Fixes

- **k8s**: Pin deployment to 1.9.1 (tag that exists in GHCR)
  ([`f17563c`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/f17563cfa8057c7dcadd1f564007aede6aa5f8d7))


## v1.9.1 (2026-04-12)

### Bug Fixes

- **ci**: Add explicit packages:write permission to docker job and use repository_owner for GHCR
  login
  ([`f90289e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/f90289e3496b4490630c19bc4a2e091ba7ae4bb6))


## v1.9.0 (2026-04-12)

### Features

- **notifications**: Notify user when carrier auth expires
  ([`11f5f5e`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/11f5f5e81b05f6959d26dbe367329957c5159f78))


## v1.8.0 (2026-04-12)

### Features

- **amazon**: Add Amazon.nl carrier with session cookie auth and enable Keel auto-updates
  ([`56dc398`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/56dc398fde50fb6b6b107fb3ccc8cf6690aff0e7))


## v1.7.0 (2026-04-12)

### Features

- **ui**: Add notification center with unread badge and browser push notifications
  ([`fd111af`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/fd111afac5e349c216b6b34656e6d5d7b5e7f0b9))


## v1.6.1 (2026-04-12)

### Bug Fixes

- Read API version from package metadata instead of hardcoded
  ([`0650367`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/0650367ac086109bd6a12237b178701885f80812))


## v1.6.0 (2026-04-12)

### Features

- **ui**: Mobile responsive, hide nav on login, protect API with auth middleware
  ([`d47c678`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/d47c678c35c1bb0abbb4bbf7fea6f24a26002c17))


## v1.5.2 (2026-04-12)

### Bug Fixes

- **ui**: Larger header icon (48px CSS, 96px retina)
  ([`fb6023d`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/fb6023d54fbe9f826f7c118ae2d69e28314df1c4))


## v1.5.1 (2026-04-12)

### Bug Fixes

- **ui**: Larger header icon, remove DWMP text, version badge pill
  ([`67929e9`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/67929e9e83f203277ad0ac5674c461f26e90f425))


## v1.5.0 (2026-04-12)

### Features

- **ui**: Add header icon, apple-touch-icon, favicon, PWA meta tags
  ([`4abdd69`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/4abdd69c35616e728e41e4ebedf941c3e08b110d))


## v1.4.0 (2026-04-12)

### Features

- **ui**: Add argon2 password auth, active/delivered split, datetime formatting, version label
  ([`a6f2384`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/a6f2384448d384c2b37455fa5c1518f0d7af583c))


## v1.3.0 (2026-04-12)

### Documentation

- Fix DPD auth type to manual_token, update API reference
  ([`5b058c5`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/5b058c567e379c388941c9074abb857e5a29847a))

### Features

- **ui**: Add Jinja2 + htmx dashboard with package timeline and accounts page
  ([`143e3fc`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/143e3fcc68f832895a6a31baeb026f8e5b271447))


## v1.2.0 (2026-04-12)

### Features

- **dpd**: Implement DPD carrier with Keycloak auth and HTML scraping
  ([`4e8b56f`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/4e8b56f6f645e218441c2fb8b452da8c14bba5cc))


## v1.1.1 (2026-04-11)

### Bug Fixes

- **dhl**: Use single-session login+fetch for cookie-based auth
  ([`2c44360`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/2c4436027c48e25d6e9d5b12d1f69c97b6fcd3d7))


## v1.1.0 (2026-04-11)

### Features

- **dhl**: Implement DHL eCommerce NL carrier with credentials login and parcel API
  ([`e282693`](https://github.com/stevendejongnl/dude-wheres-my-package/commit/e28269360f490d73e42f16318bd40080e46d2cf9))


## v1.0.0 (2026-04-11)

- Initial Release
