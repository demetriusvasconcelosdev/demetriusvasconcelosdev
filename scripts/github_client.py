"""Read public GitHub information. Tokens never travel to the image host."""

import json
import os
import time
from datetime import UTC, datetime, timedelta
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def download(req: Request, limit: int) -> bytes:
    for attempt in range(3):
        try:
            with build_opener(NoRedirect()).open(req, timeout=45) as r:
                body = r.read(limit + 1)
                if len(body) > limit:
                    raise ValueError("Response is too large")
                return body
        except HTTPError as exc:
            if exc.code in (403, 429):
                raise RuntimeError(
                    "API unavailable or rate limited. Keep the previous snapshot."
                ) from None
            if exc.code not in (500, 502, 503, 504) or attempt == 2:
                raise RuntimeError(f"GitHub returned HTTP {exc.code}") from None
        except (URLError, TimeoutError):
            if attempt == 2:
                raise RuntimeError("Network error, no assets updated") from None
        time.sleep(2**attempt)
    raise RuntimeError("No GitHub response")


def graphql(query: str, **variables) -> dict:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required for refresh")
    payload = json.dumps({"query": query, "variables": variables}).encode()
    request = Request(
        "https://api.github.com/graphql",
        payload,
        {
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
            "User-Agent": "public-profile-renderer",
        },
    )
    result = json.loads(download(request, 6_000_000))
    if result.get("errors") or not result.get("data"):
        raise RuntimeError("Incomplete GraphQL result")
    if result["data"]["rateLimit"]["remaining"] < 25:
        raise RuntimeError("Insufficient GitHub API budget")
    return result["data"]


def avatar(account: int) -> bytes:
    if type(account) is not int or account <= 0:
        raise ValueError("Invalid avatar ID")
    return download(
        Request(f"https://avatars.githubusercontent.com/u/{account}?v=4"), 4_000_000
    )


BASE = """
query($login:String!, $from:DateTime!, $to:DateTime!) {
 rateLimit{remaining}
 user(login:$login){id databaseId followers{totalCount}
  contributionsCollection(from:$from,to:$to) {
    totalIssueContributions totalPullRequestContributions restrictedContributionsCount
    contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}
  }
 }
}"""
HISTORY = """history(first:50,author:{id:$id},after:$after){
 totalCount pageInfo{hasNextPage endCursor} nodes{oid additions deletions}
}"""
REPOS = """
query($login:String!,$id:ID!,$cursor:String,$after:String){
 rateLimit{remaining}
 user(login:$login){
 repositories(first:20,after:$cursor,privacy:PUBLIC,ownerAffiliations:[OWNER],orderBy:{field:NAME,direction:ASC}){
 totalCount pageInfo{hasNextPage endCursor}
 nodes{name isFork stargazerCount languages(first:100,orderBy:{field:SIZE,direction:DESC}){
   totalCount edges{size node{name}}}
 defaultBranchRef{target{... on Commit{oid HISTORY}}}
 }}}}""".replace("HISTORY", HISTORY)
MORE = """
query($login:String!,$repo:String!,$oid:GitObjectID!,$id:ID!,$after:String){
 rateLimit{remaining}
 repository(owner:$login,name:$repo){isPrivate object(oid:$oid){...on Commit{HISTORY}}}
}""".replace("HISTORY", HISTORY)


def next_page(connection: dict) -> str | None:
    info = connection["pageInfo"]
    if not info["hasNextPage"]:
        return None
    if not info["endCursor"]:
        raise ValueError("Missing pagination cursor")
    return info["endCursor"]


def collect(profile: dict, query=graphql) -> tuple[dict, list]:
    login = profile["login"]
    now = datetime.now(UTC).replace(microsecond=0)
    start = (now - timedelta(days=364)).replace(hour=0, minute=0, second=0)
    user = query(
        BASE, **{"login": login, "from": start.isoformat(), "to": now.isoformat()}
    )["user"]
    if user["databaseId"] != profile["account_id"]:
        raise ValueError("Profile ID mismatch")
    params = {"login": login, "id": user["id"]}
    cursor = None
    repos = []
    while True:
        page = query(REPOS, **params, cursor=cursor, after=None)["user"]["repositories"]
        for repo in page["nodes"]:
            if repo["languages"]["totalCount"] != len(repo["languages"]["edges"]):
                raise ValueError("Incomplete repository languages")
            repos.append(repo)
            ref = repo.pop("defaultBranchRef")
            repo["changes"] = []
            if not ref or repo["isFork"]:
                continue
            tip = ref["target"]
            history = tip["history"]
            while True:
                repo["changes"].extend(history["nodes"])
                after = next_page(history)
                if not after:
                    break
                more = query(
                    MORE, **params, repo=repo["name"], oid=tip["oid"], after=after
                )["repository"]
                if more["isPrivate"]:
                    raise ValueError("Repository is no longer public")
                history = more["object"]["history"]
            if len(repo["changes"]) != history["totalCount"]:
                raise ValueError("Incomplete commit page")
        cursor = next_page(page)
        if not cursor:
            break
    if len(repos) != page["totalCount"] or len({r["name"] for r in repos}) != len(
        repos
    ):
        raise ValueError("Repository list changed while refreshing")
    return user, repos
