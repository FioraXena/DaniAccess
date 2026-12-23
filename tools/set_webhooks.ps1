# Puts the two Discord webhook addresses into the site's GitHub secrets, straight from the clipboard. They are never shown or saved here.
$repo = "FioraXena/DaniAccess"
foreach ($w in @(@("announcements", "DISCORD_ANNOUNCEMENTS_WEBHOOK"), @("mod updates", "DISCORD_UPDATES_WEBHOOK"))) {
  while ($true) {
    $a = Read-Host "Copy the webhook URL for the $($w[0]) channel in Discord, come back here, and press Enter. Or type S and Enter to skip"
    if ($a -match "^[sS]$") { "Skipped."; break }
    $u = "$(Get-Clipboard -Raw)".Trim()
    if ($u -notmatch "^https://(\w+\.)?discord(app)?\.com/api/webhooks/\d+/[\w-]+$") { "The clipboard does not hold a Discord webhook address. Try again."; continue }
    try { $i = Invoke-RestMethod -Uri $u } catch { "Discord does not know that webhook. Try again."; continue }
    & gh secret set $w[1] -R $repo --body $u | Out-Null
    if ($LASTEXITCODE -eq 0) { "Done: the webhook named $($i.name) is set for $($w[0])."; Set-Clipboard -Value " "; break }
    "GitHub did not take it."; break
  }
}
"Finished."
