# Sourced by daily.sh and keep.sh: digests are pushed to main, and a commit on a feature
# branch would carry them into that branch's history instead.
branch=$(git branch --show-current)
if [[ "$branch" != main ]]; then
    echo "TechWatch commits digests on main; current branch: ${branch:-detached HEAD}" >&2
    exit 1
fi
