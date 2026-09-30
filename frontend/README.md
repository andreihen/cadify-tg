# Frontend do Cadify

SPA do protótipo Cadify construída com React, TypeScript, Vite, React Router, Axios e Lucide Icons.

## Execução

```powershell
npm install
npm run dev
```

A API padrão é `http://127.0.0.1:8000`. Para usar outro endereço:

```text
VITE_API_URL=https://api.exemplo.com
```

## Validação

```powershell
npm run lint
npm run build
```

## Telas

- login;
- dashboard adaptado ao perfil;
- novo pedido e edição clínica com odontograma;
- detalhes, histórico e ações da OS;
- gestão de usuários;
- gestão de serviços e valores;
- perfil e calendário de exceções.

As permissões visuais melhoram a experiência, mas a autorização definitiva é aplicada pela API Django.
