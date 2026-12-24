![An engineering blueprint showing an axial wireframe rocket engine alongside a left title block with the Rockets Are Nostalgic rocket profile and concentric nozzle mark.](https://raw.githubusercontent.com/RocketsAreNostalgic/.github/refs/heads/main/profile/assets/ran-blueprint-header.png)

# Rockets Are Nostalgic [RAN]

WordPress plugins and tools for developers.

## RAN Booster is in Beta

[RAN Booster](https://github.com/RocketsAreNostalgic/ran-booster) is your launch pad for deploying your WordPress plugins and themes directly from Git repositories you control.

It comes with support for public and private GitHub repos built in. There's a free add-on for [Bitbucket Cloud](https://github.com/RocketsAreNostalgic/ran-booster-bitbucket), and more Git providers are on the way. If you use WP Pusher today, a [free migrator](https://github.com/RocketsAreNostalgic/ran-booster-wp-pusher-migrator) moves your plugins and themes into Booster without reinstalling them.

With Booster, your WordPress site talks directly to your Git provider, so there is no licensing service, OAuth relay or deployment proxy phoning home along the way.

Booster enables a plugin or theme to track a branch and, with webhooks, allows Push-to-Deploy. However, my favorite approach is a full PR → CI → Release workflow, so Booster can follow published GitHub releases and let WordPress offer—or, when set to Automatic, install—an eligible update through its own update system.

Booster runs on single-site WordPress, and is currently in beta. Try it on a staging site first. The [README](https://github.com/RocketsAreNostalgic/ran-booster#readme) shows you how to install it.

## Other WordPress plugins available now

Booster isn't the only one. Don't miss these RAN plugins:

- [RAN Enhanced Cover](https://github.com/RocketsAreNostalgic/ran-enhanced-cover) — background video, poster fallbacks and visitor-controlled motion in a standalone block.
- [RAN Shop Teaser for Ecwid](https://github.com/RocketsAreNostalgic/ran-shop-teaser-for-ecwid) — a dynamic Ecwid product-grid block with editor previews and caching.
- [RAN EmailOctopus for Jetpack Forms](https://github.com/RocketsAreNostalgic/ran-emailoctopus-jetpack-forms) — sends opted-in Jetpack Form submissions to EmailOctopus.
- [RAN Turnstile for Jetpack Forms](https://github.com/RocketsAreNostalgic/ran-turnstile-for-jetpack-forms) — adds Cloudflare Turnstile verification without taking over Jetpack's form handling.

I've got more up my sleeve, and they will drop as they're ready.

RAN also publishes some of the tooling behind these releases: the [RAN WP Release Updater](https://github.com/RocketsAreNostalgic/ran-wp-release-updater), [RAN Admin Shell](https://github.com/RocketsAreNostalgic/ran-admin-shell) and [RAN Booster Release Bootstrap Templates](https://github.com/RocketsAreNostalgic/ran-booster-release-bootstrap-templates). There's also [RAN WP UI Static](https://github.com/RocketsAreNostalgic/ran-wp-ui-static), a small tool that turns `@wordpress/ui` component styles into a plain stylesheet, for admin pages rendered in PHP without React.

## Found a bug, or have an idea?

Open an issue in the project it's about. [Contributing](https://github.com/RocketsAreNostalgic/.github/blob/main/CONTRIBUTING.md) says what to include.

## Who is RAN?

I’m Benjamin Rush, usually [`bnjmnrsh`](https://github.com/bnjmnrsh) online, because there's a [famous guy](https://en.wikipedia.org/wiki/Benjamin_Rush) with the same name, and then someone else went ahead and [trademarked it](https://www.facebook.com/photo/?fbid=902681143125709&set=a.582491890334868). At that point the only logical solution was to give up my vowels. I build things for the web, and I like a deep dive into JavaScript, CSS and accessibility. I write about these things and more at [Serial Enabler](https://bnjmnrsh.substack.com/).

---

Rockets Are Nostalgic is independent, and isn't affiliated with or endorsed by the other companies named here.
