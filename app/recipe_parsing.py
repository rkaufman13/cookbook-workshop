from recipe_scrapers import scrape_html
from recipe_scrapers._exceptions import SchemaOrgException
from urllib.request import urlopen, Request


def parse_recipe(url):
    try:
        html = urlopen(Request(url,headers={'User-Agent': 'Mozilla'})).read().decode("utf-8")
        scraper = scrape_html(html,url, wild_mode=True)
        recipe = {
            "title": scraper.title(),
            "instructions": scraper.instructions(),
            "ingredients": scraper.ingredients(),
            "description": scraper.description(),
            "site_name": scraper.site_name(),
            "canonical_url": scraper.canonical_url(),
            "servings": scraper.yields()
        }
        try:
            recipe['cook_time']=scraper.cook_time()
            recipe['prep_time']=scraper.prep_time()
            recipe['total_time']=scraper.total_time()
        except SchemaOrgException:
            pass
        return recipe

    except Exception as ex:
        print(f"No recipe found at {url}")
        print(ex)
        return None

if __name__ == '__main__':
    parse_recipe("https://cooking.nytimes.com/recipes/1020453-crisp-gnocchi-with-brussels-sprouts-and-brown-butter")