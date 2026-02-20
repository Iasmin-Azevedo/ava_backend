from sqlalchemy.orm import declarative_base

# Único lugar onde a Base é gerada. Todas as tabelas importam daqui - oração pra funcionar.
Base = declarative_base()