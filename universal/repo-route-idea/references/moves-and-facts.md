# Moves and GitHub facts

Read this after the owner approves a move, or when a GitHub limit decides the
verdict. The approval covers the named items and destination only. Creating a
repository, deleting files, and archiving each need their own yes.

## Move a repository back in

This order worked for two OKHP3 consolidations in December 2026.

1. **Check what else the old repository's workspace holds.** Project threads, wikis,
   releases, issues, and open pull requests don't travel with the files. List what
   has to be saved first.
2. **Compare visibility.** Content from a private repository goes into a public one
   only after the owner clears it file by file.
3. **Copy the working files only.** Leave behind copied skills, build output, and
   scaffolding the destination already has. Link to a skill by name instead of
   bringing its copy.
4. **Compare every copied file by hash.** List what matched, what was left out, and
   why. A name collision stops the copy until the owner picks a version.
5. **Fix inbound links** in READMEs, sites, manifests, and other repositories.
6. **Update the old README** to say where the work went.
7. **Archive the old repository. Don't delete it.** It keeps the full history. If your
   tools can't archive, hand that step to the owner.

If the old repository had a published site, copy its pages first and plan how
visitors to the old address will reach the new one.

## Move a folder out

1. Confirm both halves again: a reason that is true today, and something people can
   use.
2. If the folder's history can be public, split it with `git filter-repo` in a fresh
   clone so the commits come along. If any old version is private, start the new
   repository from current files instead.
3. Hand scaffolding and settings to the companion skills.
4. Compare the new repository's files with the folder by hash.
5. Replace the folder with a short pointer after the owner approves removing it.

## GitHub facts

Checked against the linked pages on 2026-12-31. Recheck before relying on one.

| Fact | Why it matters here | Source |
|---|---|---|
| A repository gets at most one Pages site, at the owner's address plus the repository name. | A second page on the same site can stay in a folder. A site that's ready to publish and can't sit under the home's address passes Address. | [What is GitHub Pages](https://docs.github.com/en/free-pro-team@latest/github/working-with-github-pages/about-github-pages) |
| In a repository owned by a personal account, a collaborator gets the whole repository. The documented levels are owner and collaborator. | Someone who should reach one folder alone passes Access. | [Permission levels](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/permission-levels-for-a-personal-account-repository) |
| Renaming a repository redirects everything except its project site address. Workflows that call an action hosted there stop working too. | Prefer a rename to a new repository when only the name is wrong and neither exception applies. | [Renaming a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/renaming-a-repository) |
| A subfolder can become a new repository with its history. Branches and tags don't come along. | Starting in a folder costs little, because splitting later keeps the commits. | [Splitting a subfolder out](https://docs.github.com/en/get-started/using-git/splitting-a-subfolder-out-into-a-new-repository) |
| Archiving makes a repository read-only, and the owner can unarchive it. | Archive is the safe end of a merge. | [Archiving repositories](https://docs.github.com/en/repositories/archiving-a-github-repository/archiving-repositories) |
| A Marketplace action needs a public repository with one action metadata file at its root. | A Marketplace listing passes Address and can't come from a private repository. | [Publishing actions](https://docs.github.com/en/actions/how-tos/create-and-publish-actions/publish-in-github-marketplace) |
| An npm package can name the folder it lives in with the `directory` key. | A published package earns a repository, but nothing in npm forces one. The owner can keep it in a folder. | [package.json](https://docs.npmjs.com/cli/v10/configuring-npm/package-json/) |
