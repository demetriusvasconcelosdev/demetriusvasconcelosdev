# Demetrius Leonardo

<picture>
  <source media="(max-width: 900px) and (prefers-color-scheme: dark)" srcset="./assets/svg/terminal-compact-dark.svg">
  <source media="(max-width: 900px)" srcset="./assets/svg/terminal-compact-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/svg/terminal-dark.svg">
  <img width="100%" src="./assets/svg/terminal-light.svg" alt="ASCII portrait of Demetrius Leonardo, Senior Software Engineer based in Ceará, Brazil. My Linux workspace includes Arch Linux, Hyprland, Zsh and Neovim.">
</picture>

<a href="https://www.dosgamesarchive.com/play/doom">
  <picture>
    <source media="(prefers-reduced-motion: reduce) and (max-width: 900px) and (prefers-color-scheme: dark)" srcset="./assets/svg/launch-still-compact-dark.svg">
    <source media="(prefers-reduced-motion: reduce) and (max-width: 900px)" srcset="./assets/svg/launch-still-compact-light.svg">
    <source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: dark)" srcset="./assets/svg/launch-still-dark.svg">
    <source media="(prefers-reduced-motion: reduce)" srcset="./assets/svg/launch-still-light.svg">
    <source media="(max-width: 900px) and (prefers-color-scheme: dark)" srcset="./assets/svg/launch-compact-dark.svg">
    <source media="(max-width: 900px)" srcset="./assets/svg/launch-compact-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="./assets/svg/launch-dark.svg">
    <img width="100%" src="./assets/svg/launch-light.svg" alt="Play DOOM, the shareware first episode, in your browser on DOS Games Archive.">
  </picture>
</a>

## Experience

I’m a Senior Software Engineer based in Ceará, Brazil. I build backend services and the web applications that use them. My work spans distributed systems, authentication and event-driven processing.

I design for the moments when a job fails, a message arrives twice or a transaction stops halfway through. That means defining what must happen together, what can run in the background and how to recover safely.

## Selected projects

### [Video encoding worker](https://github.com/demetriusvasconcelosdev/video-encoding)

**Go · RabbitMQ · Google Cloud Storage**<br>
A background worker converts MP4 uploads to MPEG-DASH streams. It publishes the result to a queue and routes failed jobs to a dead-letter exchange for investigation.

### [Survey API](https://github.com/demetriusvasconcelosdev/clean-node-api)

**TypeScript · Node.js · MongoDB**<br>
REST and GraphQL clients share the same rules for authentication, voting and results. The test suite exercises both interfaces against a temporary database.

### [Transfer simulator](https://github.com/demetriusvasconcelosdev/go-bank)

**Go · PostgreSQL**<br>
A transfer debits one account and credits another in a single database transaction. If either operation fails, both balances stay unchanged.

<details>
<summary>Profile previews on desktop and mobile</summary>

Run `npm ci` and `npm test` to render the profile locally. The browser checks both color schemes at six widths. Expand the previews below to compare the wide artwork with the compact version.

**Desktop · light theme**

![Desktop profile preview](docs/fluxo/1.png)

**Mobile · dark theme**

<img src="docs/fluxo/2.png" width="330" alt="Compact mobile profile in dark mode">

</details>
