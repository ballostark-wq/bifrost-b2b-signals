# ==============================================================================
# [22 신규구축 -> Cloudflare Pages & GitHub] 정적 브랜드 신뢰·1p 보안 허브 원클릭 전환 배포기 (v2.0.1)
# 대상 저장소: https://github.com/ballostark-wq/bifrost-b2b-signals
# 대상 호스팅: https://bifrost-b2b-signals.pages.dev ($0 무크론 정적 호스팅)
# 내장 방어: WindowsApps Python 스텁 우회 + Git Blob SHA-1 변경분 전용 동기화 + PM-18 Contents API 워크플로 등록
# ==============================================================================

param(
    [string]$PortalDir   = $PSScriptRoot,
    [string]$RepoOwner   = 'ballostark-wq',
    [string]$RepoName    = 'bifrost-b2b-signals',
    [string]$ProjectName = 'bifrost-b2b-signals',
    [string]$Branch      = 'main',
    [string]$TowerEnv    = 'C:\Ballostark_Control_Tower\.env',
    [string]$LocalEnv    = 'C:\AgentPickaxe_Factory\.env',
    [string]$X402Env     = 'C:\X402 Agent Microtoll Server\.env'
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

Write-Host '============================================================' -ForegroundColor Cyan
Write-Host '  Bifrost Data (by BalloStark Labs) $0 브랜드 신뢰·1p 보안 허브 원클릭 전환 배포기 v2.0.1 (2026-12-23)' -ForegroundColor Cyan
Write-Host '============================================================' -ForegroundColor Cyan

function Read-EnvValue([string]$EnvPath, [string]$KeyPattern) {
    if ($EnvPath -and (Test-Path -LiteralPath $EnvPath)) {
        foreach ($line in [System.IO.File]::ReadAllLines($EnvPath, [System.Text.Encoding]::UTF8)) {
            if ($line -match ('^\s*(?:' + $KeyPattern + ')\s*=\s*(.+)\s*$')) {
                $val = $Matches[1].Trim().Trim('"').Trim("'")
                if ($val) { return $val }
            }
        }
    }
    return $null
}

function Get-GitHubToken {
    foreach ($v in @($env:CONTROL_TOWER_GITHUB_TOKEN, $env:PICKAXE_GITHUB_TOKEN, $env:GITHUB_TOKEN, $env:GH_TOKEN)) {
        if ($v -and $v.Trim()) { return $v.Trim() }
    }
    $ghCmd = Get-Command gh -ErrorAction SilentlyContinue
    if ($ghCmd) {
        $tok = (& $ghCmd.Source auth token 2>$null | Out-String).Trim()
        if ($LASTEXITCODE -eq 0 -and $tok) { return $tok }
    }
    foreach ($ep in @($TowerEnv, $LocalEnv, $X402Env)) {
        $ev = Read-EnvValue -EnvPath $ep -KeyPattern 'CONTROL_TOWER_GITHUB_TOKEN|PICKAXE_GITHUB_TOKEN|GITHUB_TOKEN|GH_TOKEN'
        if ($ev) { return $ev }
    }
    throw 'GitHub 토큰을 찾을 수 없습니다. gh auth login 또는 .env 파일의 GITHUB_TOKEN을 확인해 주세요.'
}

function Find-WorkingPythonStdlib {
    $candidates = @(
        'C:\AgentPickaxe_Factory\.venv\Scripts\python.exe',
        'C:\X402 Agent Microtoll Server\.venv\Scripts\python.exe',
        'C:\Ballostark_Remote_Runner\.venv\Scripts\python.exe'
    )
    foreach ($cmdName in @('python', 'python3')) {
        $cmdObj = Get-Command $cmdName -ErrorAction SilentlyContinue
        if ($cmdObj -and $cmdObj.Source -and ($cmdObj.Source -notmatch 'WindowsApps')) {
            $candidates += $cmdObj.Source
        }
    }
    foreach ($cand in $candidates) {
        if ($cand -and (Test-Path -LiteralPath $cand)) {
            try {
                $probe = (& $cand -c "import sys; assert sys.version_info >= (3, 10); print('PY3_OK')" 2>$null | Out-String).Trim()
                if ($LASTEXITCODE -eq 0 -and $probe -match 'PY3_OK') {
                    return $cand
                }
            } catch {}
        }
    }
    return $null
}

function New-GitHubHeaders([string]$Token) {
    return @{
        'Authorization'        = ('Bearer {0}' -f $Token)
        'Accept'               = 'application/vnd.github+json'
        'X-GitHub-Api-Version' = '2022-11-28'
        'User-Agent'           = 'Bifrost-SignalPortal-Deployer/2.0.1'
    }
}

function Get-GitBlobSha1([byte[]]$Bytes) {
    $headerBytes = [System.Text.Encoding]::ASCII.GetBytes(('blob ' + $Bytes.Length + [char]0))
    $combined = New-Object byte[] ($headerBytes.Length + $Bytes.Length)
    [System.Buffer]::BlockCopy($headerBytes, 0, $combined, 0, $headerBytes.Length)
    [System.Buffer]::BlockCopy($Bytes, 0, $combined, $headerBytes.Length, $Bytes.Length)
    $sha1 = [System.Security.Cryptography.SHA1]::Create()
    try {
        return ([System.BitConverter]::ToString($sha1.ComputeHash($combined))).Replace('-', '').ToLowerInvariant()
    } finally {
        $sha1.Dispose()
    }
}

function Sync-FileViaContentsApi([string]$Token, [string]$ApiBase, [string]$LocalFile, [string]$RepoPath) {
    $headers = New-GitHubHeaders -Token $Token
    $rawBytes = [System.IO.File]::ReadAllBytes($LocalFile)
    $localSha = Get-GitBlobSha1 -Bytes $rawBytes
    $existingSha = $null
    try {
        $cur = Invoke-RestMethod -Uri ('{0}/contents/{1}?ref={2}' -f $ApiBase, $RepoPath, $Branch) -Headers $headers -Method GET
        $existingSha = $cur.sha
    } catch {
        if (-not $_.Exception.Response -or [int]$_.Exception.Response.StatusCode -ne 404) { throw }
    }
    if ($existingSha -and ($existingSha.ToLowerInvariant() -eq $localSha)) {
        Write-Host ('  [UNCHANGED] {0}' -f $RepoPath) -ForegroundColor DarkGray
        return $false
    }
    $payload = @{
        message = ('chore(portal): sync {0} (v2.0.1)' -f $RepoPath)
        content = [System.Convert]::ToBase64String($rawBytes)
        branch  = $Branch
    }
    if ($existingSha) { $payload['sha'] = $existingSha }
    $bodyBytes = [System.Text.Encoding]::UTF8.GetBytes(($payload | ConvertTo-Json -Compress))
    Invoke-RestMethod -Uri ('{0}/contents/{1}' -f $ApiBase, $RepoPath) -Headers $headers -Method PUT -Body $bodyBytes -ContentType 'application/json; charset=utf-8' | Out-Null
    Write-Host ('  [SYNC OK] {0}' -f $RepoPath) -ForegroundColor Green
    return $true
}

Push-Location -LiteralPath $PortalDir
try {
    # [1/4] 로컬 파이썬 사용 가능 시 사전 정적 빌드 & Fail-Closed 게이트 점검 (100% 표준 라이브러리, 외부 스크래핑 0건)
    $pyExe = Find-WorkingPythonStdlib
    if ($pyExe) {
        Write-Host ('[1/4] 로컬 Python 감지({0}) -> 오프라인 셀프테스트 및 28개 호환 라우트 빌드 검증 실행...' -f $pyExe) -ForegroundColor Yellow
        & $pyExe -W error::SyntaxWarning scripts/verify_dist_gate.py --selftest
        if ($LASTEXITCODE -ne 0) { throw '로컬 셀프테스트(verify_dist_gate.py --selftest) 실패' }
        & $pyExe scripts/build_static_portal.py --output-dir dist
        if ($LASTEXITCODE -ne 0) { throw '로컬 정적 빌드(build_static_portal.py) 실패' }
        & $pyExe scripts/verify_dist_gate.py --dist-dir dist
        if ($LASTEXITCODE -ne 0) { throw '정적 포털 하드 게이트(verify_dist_gate.py --dist-dir dist) 검증 실패' }
    } else {
        Write-Host '[1/4] 로컬 Python 생략 -> GitHub Actions(Python 3.12)에서 정적 빌드·검증·배포를 수행합니다.' -ForegroundColor Yellow
    }

    # [2/4] GitHub 저장소 확인 및 변경 파일만 정밀 동기화 (scripts/fetch_live_samples.py 및 배포기 최우선 반영)
    $ghToken = Get-GitHubToken
    $headers = New-GitHubHeaders -Token $ghToken
    $apiBase = ('https://api.github.com/repos/{0}/{1}' -f $RepoOwner, $RepoName)

    $repoExists = $false
    try {
        $null = Invoke-RestMethod -Uri $apiBase -Headers $headers -Method GET
        $repoExists = $true
    } catch {
        if (-not $_.Exception.Response -or [int]$_.Exception.Response.StatusCode -ne 404) { throw }
    }

    if (-not $repoExists) {
        Write-Host ('[2/4] GitHub 저장소 생성 중 (Zero-CS has_issues=false): {0}/{1}' -f $RepoOwner, $RepoName) -ForegroundColor Cyan
        $createPayload = @{
            name        = $RepoName
            description = 'Bifrost Data (by BalloStark Labs) Official Brand Trust, 1-Page Security Attestation & B2B Schema Hub'
            homepage    = ('https://{0}.pages.dev' -f $ProjectName)
            private     = $false
            has_issues  = $false
            has_projects= $false
            has_wiki    = $false
            auto_init   = $true
        }
        $createBytes = [System.Text.Encoding]::UTF8.GetBytes(($createPayload | ConvertTo-Json -Compress))
        Invoke-RestMethod -Uri 'https://api.github.com/user/repos' -Headers $headers -Method POST -Body $createBytes -ContentType 'application/json; charset=utf-8' | Out-Null
        Start-Sleep -Seconds 3
    } else {
        Write-Host ('[2/4] 기존 GitHub 저장소 변경분 동기화 중: {0}/{1}' -f $RepoOwner, $RepoName) -ForegroundColor Cyan
    }

    $syncTargets = @(
        'scripts/fetch_live_samples.py',
        'deploy_portal_to_github_and_cf.ps1',
        'scripts/build_static_portal.py',
        'scripts/verify_dist_gate.py',
        'config/affiliates.json',
        'config/pages_manifest.json',
        'config/ai_agents_benchmark_v1.json',
        'README.md',
        'requirements.txt',
        '.gitignore',
        'PARTNER_APPLICATION_KIT.md',
        'CROSS_TASK_BACKLINK_PATCHES.md',
        'HANDOVER_NOTE_TEMPLATE.md',
        'data/snapshots/.gitkeep'
    )
    $changedCount = 0
    foreach ($rel in $syncTargets) {
        $full = Join-Path $PortalDir ($rel -replace '/', '\')
        if (Test-Path -LiteralPath $full) {
            if (Sync-FileViaContentsApi -Token $ghToken -ApiBase $apiBase -LocalFile $full -RepoPath $rel) {
                $changedCount++
            }
        }
    }

    # [3/4] PM-18 방어: GitHub Actions $0 무크론 정적 배포 워크플로 동기화
    Write-Host '[3/4] Contents API로 $0 무크론 정적 배포 워크플로 확인/동기화 중 (PM-18)...' -ForegroundColor Cyan
    if (Sync-FileViaContentsApi -Token $ghToken -ApiBase $apiBase -LocalFile (Join-Path $PortalDir '.github\workflows\build_and_deploy_pages.yml') -RepoPath '.github/workflows/build_and_deploy_pages.yml') {
        $changedCount++
    }

    # [4/4] 로컬 Cloudflare 시크릿 존재 시 갱신 + 최신 HEAD 커밋 기준 워크플로 가동 및 완료 확인
    Write-Host '[4/4] GitHub Actions 클라우드 빌드·Cloudflare Pages 배포 확인 중...' -ForegroundColor Cyan
    $cfTok = $env:CLOUDFLARE_API_TOKEN
    $cfAcc = $env:CLOUDFLARE_ACCOUNT_ID
    if (-not $cfTok) {
        foreach ($ep in @($TowerEnv, $LocalEnv, $X402Env)) {
            $cfTok = Read-EnvValue -EnvPath $ep -KeyPattern 'CLOUDFLARE_API_TOKEN'
            if ($cfTok) { break }
        }
    }
    if (-not $cfAcc) {
        foreach ($ep in @($TowerEnv, $LocalEnv, $X402Env)) {
            $cfAcc = Read-EnvValue -EnvPath $ep -KeyPattern 'CLOUDFLARE_ACCOUNT_ID'
            if ($cfAcc) { break }
        }
    }
    if ($cfTok -and $cfAcc -and (Get-Command gh -ErrorAction SilentlyContinue)) {
        $prevGh = $env:GH_TOKEN
        try {
            $env:GH_TOKEN = $ghToken
            $cfTok.Trim() | & gh secret set CLOUDFLARE_API_TOKEN -R ('{0}/{1}' -f $RepoOwner, $RepoName) 2>$null | Out-Null
            $cfAcc.Trim() | & gh secret set CLOUDFLARE_ACCOUNT_ID -R ('{0}/{1}' -f $RepoOwner, $RepoName) 2>$null | Out-Null
        } finally {
            $env:GH_TOKEN = $prevGh
        }
    }

    $headSha = $null
    try {
        $headObj = Invoke-RestMethod -Uri ('{0}/commits/{1}' -f $apiBase, $Branch) -Headers $headers -Method GET
        $headSha = [string]$headObj.sha
    } catch {}

    $targetRunUrl = $null
    for ($w = 1; $w -le 2; $w++) {
        Start-Sleep -Seconds 3
        try {
            $runsChk = Invoke-RestMethod -Uri ('{0}/actions/workflows/build_and_deploy_pages.yml/runs?per_page=5' -f $apiBase) -Headers $headers -Method GET
            if ($runsChk -and $runsChk.workflow_runs) {
                foreach ($r in $runsChk.workflow_runs) {
                    $shaMatch = (-not $headSha) -or ([string]$r.head_sha -eq $headSha)
                    if ($shaMatch -and ($r.status -in @('queued', 'in_progress') -or ($changedCount -gt 0 -and $r.status -eq 'completed' -and $r.conclusion -eq 'success'))) {
                        $targetRunUrl = [string]$r.html_url
                        break
                    }
                }
            }
        } catch {}
        if ($targetRunUrl) { break }
    }

    if (-not $targetRunUrl) {
        $dispatchBody = [System.Text.Encoding]::UTF8.GetBytes((@{ ref = $Branch } | ConvertTo-Json -Compress))
        Invoke-RestMethod -Uri ('{0}/actions/workflows/build_and_deploy_pages.yml/dispatches' -f $apiBase) -Headers $headers -Method POST -Body $dispatchBody -ContentType 'application/json; charset=utf-8' | Out-Null
        Write-Host '  [DISPATCHED] workflow_dispatch 트리거 발송 완료' -ForegroundColor Green
        Start-Sleep -Seconds 4
    } else {
        Write-Host ('  [HEAD RUN DETECTED] 최신 HEAD 워크플로 실행 중: {0}' -f $targetRunUrl) -ForegroundColor Cyan
    }

    # 최대 120초 폴링하여 최신 HEAD 커밋 기준 최종 GREEN 성공 여부 즉시 출력
    $finalStatus = 'in_progress'
    $finalConclusion = ''
    $finalUrl = ('https://github.com/{0}/{1}/actions' -f $RepoOwner, $RepoName)
    for ($p = 1; $p -le 24; $p++) {
        Start-Sleep -Seconds 5
        try {
            $rList = Invoke-RestMethod -Uri ('{0}/actions/workflows/build_and_deploy_pages.yml/runs?per_page=5' -f $apiBase) -Headers $headers -Method GET
            if ($rList -and $rList.workflow_runs) {
                foreach ($candRun in $rList.workflow_runs) {
                    if ((-not $headSha) -or ([string]$candRun.head_sha -eq $headSha)) {
                        $finalStatus = [string]$candRun.status
                        $finalConclusion = [string]$candRun.conclusion
                        $finalUrl = [string]$candRun.html_url
                        break
                    }
                }
                if ($finalStatus -eq 'completed') { break }
            }
        } catch {}
    }

    if ($finalStatus -eq 'completed' -and $finalConclusion -eq 'success') {
        Write-Host ('[SUCCESS] 클라우드 빌드·게이트·Cloudflare Pages 배포 완료! ({0})' -f $finalUrl) -ForegroundColor Green
        Write-Host ('  - 브랜드 허브 홈 : https://{0}.pages.dev/' -f $ProjectName) -ForegroundColor Green
        Write-Host ('  - 1p 보안 증빙   : https://{0}.pages.dev/security/' -f $ProjectName) -ForegroundColor Green
    } elseif ($finalStatus -eq 'completed') {
        throw ('GitHub Actions 워크플로 실패 (conclusion=' + $finalConclusion + '): ' + $finalUrl)
    } else {
        Write-Host ('[RUNNING] 클라우드 배포 진행 중 (백그라운드 완주 예정): {0}' -f $finalUrl) -ForegroundColor Yellow
    }
} finally {
    Pop-Location
}
