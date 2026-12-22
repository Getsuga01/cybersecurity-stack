FROM projectdiscovery/nuclei:latest

WORKDIR /opt/nuclei

# Copiar templates customizados e alvos de exemplo
COPY templates/ /opt/nuclei/templates/
COPY targets.txt /opt/nuclei/targets.txt

# Diretório para resultados
RUN mkdir -p /opt/nuclei/results

# Entry point padrão: lista templates disponíveis
ENTRYPOINT ["nuclei"]
CMD ["-version"]
