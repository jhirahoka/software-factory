# Comandos graphify

## Instalación

```powershell
python -m pip install -U graphifyy
```

## Regenerar

```text
/graphify . --update
```

En Windows, si el ejecutable `graphify` falla por su trampoline de Python:

```powershell
$python = Get-Content -LiteralPath graphify-out/.graphify_python -Raw
& $python -m graphify update .
```
