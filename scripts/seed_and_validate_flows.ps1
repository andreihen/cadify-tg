param(
    [string]$BaseUrl = 'http://127.0.0.1:8000',
    [string]$DentistaUsuario = 'dentista',
    [string]$OperadorUsuario = 'operador',
    [string]$GestorUsuario = 'admin',
    [string]$Senha = 'Password123'
)

$ErrorActionPreference = 'Stop'
$apiUrl = "$($BaseUrl.TrimEnd('/'))/api"
$runId = Get-Date -Format 'yyyyMMdd-HHmmss'
$prefix = "FLUXO-QA-$runId"
$assetPath = Join-Path $PSScriptRoot '..\src\test_assets\cadify_fluxo_teste.stl'
$results = [System.Collections.Generic.List[object]]::new()

function Get-AuthHeaders([string]$usuario) {
    $token = Invoke-RestMethod -Method Post -Uri "$apiUrl/token/" -ContentType 'application/json' -Body (@{
        username = $usuario
        password = $Senha
    } | ConvertTo-Json)
    return @{ Authorization = "Bearer $($token.access)" }
}

function Invoke-JsonApi {
    param(
        [string]$Method,
        [string]$Path,
        [hashtable]$Headers,
        [object]$Body
    )
    $params = @{
        Method = $Method
        Uri = "$apiUrl$Path"
        Headers = $Headers
    }
    if ($null -ne $Body) {
        $params.ContentType = 'application/json'
        $params.Body = $Body | ConvertTo-Json -Depth 10
    }
    return Invoke-RestMethod @params
}

function New-TestOrder([string]$scenario, [hashtable]$headers, [int]$tooth = 11) {
    $elements = @{}
    $elements["$tooth"] = @('Coroa Sobre Preparo')
    return Invoke-JsonApi -Method Post -Path '/pedidos/' -Headers $headers -Body @{
        nome_paciente = "$prefix - $scenario"
        sexo = 'F'
        dentes = "$tooth"
        elementos = ($elements | ConvertTo-Json -Compress)
        tipo_servico = 'Coroa Sobre Preparo'
        observacoes = "Caso fictício criado para validar o cenário $scenario."
        urgente = $false
    }
}

function Get-Order([int]$id, [hashtable]$headers) {
    return Invoke-JsonApi -Method Get -Path "/pedidos/$id/" -Headers $headers -Body $null
}

function Invoke-Action([int]$id, [string]$action, [hashtable]$headers, [hashtable]$body) {
    return Invoke-JsonApi -Method Post -Path "/pedidos/$id/$action/" -Headers $headers -Body $body
}

function Assert-Equal($actual, $expected, [string]$message) {
    if ($actual -ne $expected) {
        throw "$message Esperado: '$expected'; recebido: '$actual'."
    }
}

function Assert-HttpStatus([scriptblock]$action, [int]$expected, [string]$message) {
    try {
        & $action | Out-Null
        throw "$message A chamada foi aceita, mas deveria retornar HTTP $expected."
    }
    catch {
        $status = [int]$_.Exception.Response.StatusCode
        if ($status -ne $expected) {
            throw "$message Esperado HTTP $expected; recebido HTTP $status."
        }
    }
}

$dentistaHeaders = Get-AuthHeaders $DentistaUsuario
$operadorHeaders = Get-AuthHeaders $OperadorUsuario
$gestorHeaders = Get-AuthHeaders $GestorUsuario
$usuarios = Invoke-JsonApi -Method Get -Path '/usuarios/' -Headers $gestorHeaders -Body $null
$usernames = @($usuarios.username)
$userIds = @($usuarios.id)
$operadorIndex = -1
for ($i = 0; $i -lt $usernames.Count; $i++) {
    if ($usernames[$i] -eq $OperadorUsuario) {
        $operadorIndex = $i
        break
    }
}
if ($operadorIndex -lt 0) {
    throw "Operador '$OperadorUsuario' não encontrado."
}
$operadorId = [int]$userIds[$operadorIndex]

# Cenário 1: permanece pendente e recebe anexo clínico.
$pending = New-TestOrder 'PENDENTE' $dentistaHeaders 11
$pendingForm = @{
    arquivo = Get-Item -LiteralPath $assetPath
    descricao = 'Scanner fictício para teste'
}
Invoke-RestMethod -Method Post -Uri "$apiUrl/pedidos/$($pending.id)/upload_anexo/" -Headers $dentistaHeaders -Form $pendingForm | Out-Null
Assert-HttpStatus {
    Invoke-Action $pending.id 'aprovar_caso' $dentistaHeaders @{ updated_at = (Get-Order $pending.id $dentistaHeaders).updated_at }
} 409 'Pedido pendente não pode ser aprovado.'
$results.Add([pscustomobject]@{cenario='Pendente com anexo'; id=$pending.id; esperado='PENDENTE'})

# Cenário 2: ciclo completo até FINALIZADO.
$finalizado = New-TestOrder 'FINALIZADO' $dentistaHeaders 12
Invoke-Action $finalizado.id 'atribuir_operador' $gestorHeaders @{
    operador_id = $operadorId
    updated_at = (Get-Order $finalizado.id $gestorHeaders).updated_at
} | Out-Null
Assert-HttpStatus {
    Invoke-Action $finalizado.id 'iniciar_producao' $dentistaHeaders @{ updated_at = (Get-Order $finalizado.id $dentistaHeaders).updated_at }
} 403 'Dentista não pode iniciar produção.'
Invoke-Action $finalizado.id 'iniciar_producao' $operadorHeaders @{
    updated_at = (Get-Order $finalizado.id $operadorHeaders).updated_at
} | Out-Null
$finalForm = @{
    arquivo_entregavel = Get-Item -LiteralPath $assetPath
    updated_at = (Get-Order $finalizado.id $operadorHeaders).updated_at
}
Invoke-RestMethod -Method Post -Uri "$apiUrl/pedidos/$($finalizado.id)/finalizar_caso/" -Headers $operadorHeaders -Form $finalForm | Out-Null
Assert-HttpStatus {
    Invoke-Action $finalizado.id 'aprovar_caso' $operadorHeaders @{ updated_at = (Get-Order $finalizado.id $operadorHeaders).updated_at }
} 403 'Operador não pode aprovar o próprio trabalho.'
Invoke-Action $finalizado.id 'aprovar_caso' $dentistaHeaders @{
    updated_at = (Get-Order $finalizado.id $dentistaHeaders).updated_at
} | Out-Null
$results.Add([pscustomobject]@{cenario='Fluxo completo'; id=$finalizado.id; esperado='FINALIZADO'})

# Cenário 3: dentista devolve o entregável para o operador.
$retrabalhoOperador = New-TestOrder 'RETRABALHO-OPERADOR' $dentistaHeaders 13
Invoke-Action $retrabalhoOperador.id 'atribuir_operador' $gestorHeaders @{
    operador_id = $operadorId
    updated_at = (Get-Order $retrabalhoOperador.id $gestorHeaders).updated_at
} | Out-Null
Invoke-Action $retrabalhoOperador.id 'iniciar_producao' $operadorHeaders @{
    updated_at = (Get-Order $retrabalhoOperador.id $operadorHeaders).updated_at
} | Out-Null
$reworkForm = @{
    arquivo_entregavel = Get-Item -LiteralPath $assetPath
    updated_at = (Get-Order $retrabalhoOperador.id $operadorHeaders).updated_at
}
Invoke-RestMethod -Method Post -Uri "$apiUrl/pedidos/$($retrabalhoOperador.id)/finalizar_caso/" -Headers $operadorHeaders -Form $reworkForm | Out-Null
Invoke-Action $retrabalhoOperador.id 'solicitar_retrabalho' $dentistaHeaders @{
    motivo_retrabalho = 'Teste: ajustar contato proximal do elemento.'
    updated_at = (Get-Order $retrabalhoOperador.id $dentistaHeaders).updated_at
} | Out-Null
$results.Add([pscustomobject]@{cenario='Retrabalho do operador'; id=$retrabalhoOperador.id; esperado='RETRABALHO_OPERADOR'})

# Cenário 4: operador solicita novo material ao cliente.
$retrabalhoCliente = New-TestOrder 'RETRABALHO-CLIENTE' $dentistaHeaders 14
Invoke-Action $retrabalhoCliente.id 'atribuir_operador' $gestorHeaders @{
    operador_id = $operadorId
    updated_at = (Get-Order $retrabalhoCliente.id $gestorHeaders).updated_at
} | Out-Null
Invoke-Action $retrabalhoCliente.id 'iniciar_producao' $operadorHeaders @{
    updated_at = (Get-Order $retrabalhoCliente.id $operadorHeaders).updated_at
} | Out-Null
Invoke-Action $retrabalhoCliente.id 'solicitar_retrabalho_cliente' $operadorHeaders @{
    motivo_retrabalho = 'Teste: arquivo de escaneamento incompleto.'
    updated_at = (Get-Order $retrabalhoCliente.id $operadorHeaders).updated_at
} | Out-Null
$results.Add([pscustomobject]@{cenario='Correção pelo cliente'; id=$retrabalhoCliente.id; esperado='RETRABALHO_CLIENTE'})

# Cenário 5: cancelamento preserva a OS e o histórico.
$cancelado = New-TestOrder 'CANCELADO' $dentistaHeaders 15
Invoke-Action $cancelado.id 'cancelar_caso' $dentistaHeaders @{
    updated_at = (Get-Order $cancelado.id $dentistaHeaders).updated_at
} | Out-Null
$results.Add([pscustomobject]@{cenario='Cancelamento'; id=$cancelado.id; esperado='CANCELADO'})

# Validação consolidada de status e histórico.
foreach ($result in $results) {
    $order = Get-Order $result.id $gestorHeaders
    $history = Invoke-JsonApi -Method Get -Path "/pedidos/$($result.id)/historico/" -Headers $gestorHeaders -Body $null
    Assert-Equal $order.status $result.esperado "Status incorreto no cenário '$($result.cenario)'."
    if (@($history).Count -lt 2) {
        throw "O cenário '$($result.cenario)' não registrou histórico suficiente."
    }
    $result | Add-Member -NotePropertyName historico -NotePropertyValue @($history).Count
}

$operatorOrders = Invoke-JsonApi -Method Get -Path '/pedidos/' -Headers $operadorHeaders -Body $null
$operatorIds = @($operatorOrders.id)
Assert-Equal ($operatorIds -contains $pending.id) $false 'Operador visualizou caso pendente não atribuído.'
Assert-Equal ($operatorIds -contains $cancelado.id) $false 'Operador visualizou caso cancelado não atribuído.'
Assert-Equal ($operatorIds -contains $finalizado.id) $true 'Operador não visualizou caso que lhe foi atribuído.'

Write-Output "VALIDAÇÃO CONCLUÍDA: $prefix"
$results | Format-Table -AutoSize
