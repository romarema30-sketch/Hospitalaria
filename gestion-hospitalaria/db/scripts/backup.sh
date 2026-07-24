#!/bin/bash
# RNF: copias de seguridad automaticas cada noche (02:00 hora de Guatemala)
set -e
export TZ=America/Guatemala
echo "Servicio de respaldo iniciado. Ejecucion diaria a las 02:00."

while true; do
  AHORA=$(date +%H%M)
  if [ "$AHORA" == "0200" ]; then
    FECHA=$(date +%Y%m%d_%H%M)
    DESTINO="/backups/hospital_${FECHA}.dmp"
    echo "[$(date)] Generando respaldo en ${DESTINO}"
    expdp "${DB_USER}/${DB_PASSWORD}@${DB_DSN}" \
      schemas="${DB_USER}" \
      directory=DATA_PUMP_DIR \
      dumpfile="hospital_${FECHA}.dmp" \
      logfile="hospital_${FECHA}.log" || echo "Fallo el respaldo"
    # Retencion: 30 dias
    find /backups -name "hospital_*.dmp" -mtime +30 -delete
    sleep 61
  fi
  sleep 30
done
