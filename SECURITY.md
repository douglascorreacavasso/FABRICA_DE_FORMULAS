# Segurança e privacidade

A Fábrica de Fórmulas foi projetada para execução local. Não é um servidor de internet nem um serviço multiusuário. O servidor vincula-se a `127.0.0.1`, valida Host/Origin e usa um interpretador de expressões com operações restritas. Essas medidas não equivalem a uma auditoria de segurança completa. Arquivos importados são processados localmente, mas bibliotecas de decodificação devem permanecer atualizadas. Não abra arquivos não confiáveis sem precauções. A instalação inicial do modo fonte e a compilação baixam dependências.

Os bancos de dados locais não são criptografados por esta aplicação. Proteja o perfil Windows, faça backups e não envie a pasta `dados/` ao GitHub. Não exponha a porta local por proxy/túnel. O programa não contém integração remota automática com Nerael. A interface local pode conservar preferências no armazenamento WebView/navegador.

Relate vulnerabilidades de forma privada ao autor: douglas.cavasso@gmail.com. Inclua versão e passos reproduzíveis, sem dados pessoais ou credenciais. Não publique exploits ou bancos de terceiros em issues.
