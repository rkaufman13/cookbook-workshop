# Let's Build a Cookbook in Python

This is the code repo for both the backend and frontend for a little cookbook app. Set it up as instructed, and you can email yourself recipes, which will be posted on your cooking blog. This is a hyper-specific use case, but I'm sure you can think of other uses for an email-to-blog service.

## Prerequisites

- A laptop with Python installed and an IDE of your choice.

  NB: The instructions here all assume a *nix-like machine (MacOS,Linux, or WSL on Windows). Powershell is not supported. If you are a Powershell user and feel comfortable translating the commands here from *nix to Windows, please go ahead! (And feel free to open a PR with doc updates.)

- A github account
- A proxiedmail account
- A vercel account

As of December 2026, all these products have a free tier.

## The backend

1. Fork this repo on Github, then clone it to your local.
2. Set up a virtual environment and install the requirements:

   ```bash
   cd cookbook-workshop
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. Copy the .env.example file to .env.

   ```bash
   cp .env.example .env
   ```

4. We will leave the placeholders alone for now. For now, let's see if the app starts and accepts traffic.

   ```bash
   python app/start.py
   ```

   If you see `Uvicorn running on http://0.0.0.0:8013`, congratulations.

   If not, you can attempt to debug, or you can skip ahead. Running the app locally is not a prerequisite to deploying it, it's just a nice to have.

5. If the app is running, make a test request to the health endpoint.

   ```bash
   curl localhost:8013`
   ```

   (Or with Postman/Bruno, just do a GET to that address.)

   You should see "Hello, world."

6. Make a test request to the test recipe endpoint.

```bash
curl --request POST \
  --url http://localhost:8013/test-message \
  --header 'Content-Type: application/json' \
  --data '{
  "payload": {
    "Date": "2026-12-14",
    "from": "Rachel",
    "stripped-text": "Hi! This is my favorite recipe: https://www.justonecookbook.com/toshikoshi-soba/",
    "recipient": "fill_this_in"
      }
    }'
```

Or in Postman/Bruno:
![A screenshot of the payload](/docs/postman-example.png)

What you should get back: the recipe, parsed as a structured JSON object.

You could also send a test message to the main endpoint, but you'll get a 5xx error, because we haven't set up the appropriate env vars. Let's do that next.

### Github username and repo

Put in your username and the name of the repo you forked (probably `cookbook-workshop` unless you renamed it).

### Proxiedmail account

If you didn't set up an account prior to the workshop starting, do so now at proxiedmail.com. You will be asked to answer a few quiz questions, but you can just go back to proxiedmail.com/en/board if you want to skip them. You will also need to confirm your real email address.

Fill in the "create proxy-email" section as such:

Proxy address: your username of choice, or it can be random

Choose domain: if you have your own domain (or
bought one), add the DNS details as instructed on the page, otherwise, choose @pxdmail.net or @proxiedmail.com

Enter your real email in the final space.

![Screenshot showing the configuration for Proxiedmail](/docs/proxiedmail.png)

Save the proxiedmail address (e.g. news-5fff84@proxiedmail.com) to your .env file as `admin_email`.

> #### A note about the `admin_email` env var
>
> This is "security through obscurity." Essentially, it means that anyone making a manual request to your endpoint who doesn't know your Proxiedmail address will have their request rejected before anything major runs (FastAPI will reject upon receipt). It doesn't prevent someone from spamming your public endpoint anyway, and it doesn't prevent someone from opening PRs on your repo if they guess the secret email. Therefore, this is not suitable for a prod project that isn't a small side project. If you're going to productionize this (not sure you should, but you do you), look for a vendor that offers SIGNED inbound webhooks. I believe inbound.new is a product that meets these requirements but I haven't tried it (and it has no free tier).

### Github PAT

Now we need a github Personal Access Token! This is required to make PRs on your behalf.

A PAT can be scoped to all repos you own, or to specific ones. The more fine-grained the access, the better, so we're going to scope it to just the repo you forked.

Visit https://github.com/settings/personal-access-tokens/new and ensure that you're looking at the "Fine-grained personal access token" page.

Give it a name, a description (if you like), and adjust the expiration date to your liking. If you're not planning to keep this project going after today, feel free to let the token expire after 7 days. If you're hoping to keep it up, set it to 90 days or even never. Select the repo you forked and give the token access to:

- Read access to metadata
- Read and Write access to pull requests
- read and write access to "contents"

Once the token is generated, save its value to your .env file. You won't be able to see this again, so make sure it's copied before you navigate away (but you can always regenerate if you need to).

You could now restart your local copy of the app and make another POST request to the recipe endpoint and in theory get a 200.

But now let's deploy the backend!

### Deploying to Vercel

For this project we are using Vercel, which has a free tier, and we are deploying a containerized version of the project, which is a relatively new option but lets us extend the base image with a few system packages.

First, if you've made any changes to the code, make sure to push them back up to github.

Then, take a look at the Dockerfile in the root of the directory. It's super simple; it installs a number of dependencies, copies the contents of /app into the container, installs requirements, and sets environment variables that Vercel will inject.

Note: This is also not best security practice for secrets, BUT:

1. Our PAT is scoped with very limited permissions
2. We're not publishing the docker image anywhere (which is the common vector from which secrets are extracted)
3. Vercel is aware of the issue and I hope it will be fixed soon
4. This is probably the best we can do with free software! Please get in touch if you know of a better way :)

Create a free Vercel account if you don't already have one. (Side note: in Settings->General there's an option to turn off data sharing to train AI models, if that's something you are interested in toggling off. There's a separate but otherwise identical toggle within the Project's settings, which must be toggled separately.)

Create a new project. Search for your repo, give Vercel access if need be. (Note: this is different than pasting in the repo link, do not ask me why.)

Under "Application Preset, choose Container. Don't worry about "possible configuration mismatch".

When given an opportunity to add .env variables,paste in the contents of your .env file. Hit "deploy." This will take a few minutes. Do a victory lap, grab a drink, etc.

If the deploy succeeds without errors, Vercel will automatically generate a domain for your project. You'll see it if you click "continue to project." You should now be able to cURL to your public endpoint:

`curl -L yourdomain.vercel.app`

If you see a hello, world, you can now configure the webhooks on proxiedmail.

Go back to proxiedmail. Look for "set up/manage webhook (Developer Only)" on your setup email. Add the webhook url:

`yourdomain.vercel.app/incoming-message`

then save.

You now have a working backend! Test it by emailing your proxiedmail address. you@proxiedmail.com or yourcustomaddress@yourcustomdomain.com

![A screenshot showing an email to your personal proxiedmail address.](/docs/sample-email.png)

Send something like that, and you should see logs on the proxiedmail webhook page indicating that the webhook was sent; you should ALSO see an API response from your Vercel server either indicating that a URL was found and processed, a URL was found but not processed as a recipe(no recipe found on the site, or the site isn't supported by the recipescrapers library), or that no URLs were present in the message.

If all went well, the server also pinged back to Github to create a pull request! Go check!

## About the frontend

Our frontend is using Jekyll, a static-site generator that takes Markdown files and templates using the Liquid template system and uses those files and templates to generate HTML that is served from anywhere that can host static files. Github pages is free and can do this, so we're using Github Pages plus a couple actions.

Look at the existing template in `recipe-template.markdown`. It's so basic. It has a bunch of config options in a key:value format, separated by two lines of hyphens. This is called "front matter" in Jekyll and is required. This is a template; take a look at the example.markdown file in the frontend to see what a filled-in template looks like.

Below the front matter we have the post content, which in this case is just the recipe ingredients followed by the instructions.

As we saw from `templatizer.py` we just need to copy that template and fill in the placeholders with our desired values, and write it as a markdown file to our frontend. Github actions takes care of the rest.

> #### Additional Jekyll resources
>
> If you want to modify the base theme, you must do the following:

> - look at the source code for minima ([found on github here](https://github.com/jekyll/minima))
>   - look in `_layouts`
>   - within that folder, there are four template files used by the theme.
>   - Copy the contents of the template you want to modify into a file in your repo in the same place. So if you want to modify `_layouts/page.html`, copy it into `frontend/_layouts/page.html` in your repo. (Note: You can also find the source locally IF you have Ruby installed and the theme gem installed; this is out of scope for this workshop, but instructions are available [here](https://jekyllrb.com/docs/themes/#overriding-theme-defaults).)
> - Now you may modify as desired. Your local copy of the file will override the remote theme file when you either build the site locally (requires ruby installed; out of scope for this workshop) or when Github Pages builds it for you.

> ## Some Jekyll basics

> - **front matter**: each post must have front matter to be treated as a post. Front matter must be valid YAML (or nothing) set between triple-dashed lines. You can set predefined variables or create your own. At a bare minimum you must need two triple-dashed lines to get Jekyll to process your file.
> - **Post content**: written in Markdown, which thanks to the last few years I do not need to explain to you (but there's a good cheatsheet [here](https://markdown.org/cheat-sheet/))
> - **Templates**: use Liquid syntax, SASS, and HTML. (If, like me, you never wrapped your head around SASS, you can also insert your own custom "vanilla" CSS style sheet. Basics on that are pre-filled for you in `/frontend/includes/custom-css.html`).
>   - Liquid was first developed by Shopify, so you'll see lots of references to Shopify in docs.
>   - Fairly good cheatsheet [here](https://shortcode.dev/liquid-cheatsheet). TLDR:
>     - use `{% %}` for logic, `{{}}` for output
>     - use pipes (`|`) to apply filters (text transformations, sorts, etc)
>     - always close your `{% if condition %}` and `{% for item in list %}` loops with `{%endif%}` or `{%endfor%}` as appropriate
>     - and don't worry about it if you don't want to learn a new language today! The template is set up without any need to customize; only customize the template if you're feeling it!

## Final steps: let's deploy

In github's settings, go to Pages, make sure "deploy from a branch" is checked, and choose `gh-pages` as the branch. If a deploy isn't kicked off automatically, go to "Actions" and run "Deploy Github to Pages on a Branch." When the action finishes (should be less than 1 minute), your site will be visible on yourusername.github.io/cookbook-workshop.

You also hopefully have an open PR on your repo, from the test email you sent. There's a "deploy preview" action built into this repo that runs on every PR touching a markdown file. Find your PR and click into it to see the "deploy preview". If all looks good, approve and merge, and then your recipe will be live on your site!

#### Additional resources

- [Nginx tutorial](https://ishortn.ink/UXrFkoHxx)
- [Free hosting resources](https://github.com/ripienaar/free-for-dev?tab=readme-ov-file#paas)
- [Why the small web?](https://smallweb.page/why)
- [ProxiedMail](https://proxiedmail.com)
