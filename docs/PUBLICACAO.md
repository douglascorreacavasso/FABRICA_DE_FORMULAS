# Publicação — V2.4.4

A raiz do ZIP é a raiz do repositório. Preserve `.git`, retire arquivos antigos de instaladores online e acervo longo, faça commit. O workflow `distribuicao.yml` executa no push para main, tags v* ou manualmente. O job `native` constrói e testa pacotes nos cinco runners; `gate` reúne artefatos e confere versão, commit e hash. O job `publish` somente aceita uma tag igual a VERSION e o SHA aprovado explicitamente pelo responsável; configure o ambiente release com revisão obrigatória. Não marque o SHA como aprovado antes de concluir o protocolo de homologação.

O workflow `pages.yml` publica somente site e recursos visuais. A página usa API GitHub para verificar a Release da versão atual, presença dos quatro binários, hashes da plataforma e marcador do commit. Se a API falhar ou não existir Release, os botões não apontam para binários experimentais. Não publique o acervo separado. Os relatórios da matriz devem ser guardados.

Este ZIP não contém executáveis operacionais pré-compilados. O código de recuperação antigo continua disponível para desenvolvimento e não deve ser fornecido a beta testers.
