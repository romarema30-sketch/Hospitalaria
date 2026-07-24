import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

const BASE = '/api';

export interface Paciente {
  id: number; nombre: string; fecha_nacimiento: string; identificacion: string;
  contacto: string; responsable_legal_id: number | null; es_menor: boolean; activo: boolean;
}
export interface Cita {
  id: number; paciente_id: number; medico_id: number; fecha_hora: string;
  estado: string; canal: string;
}
export interface Medicamento {
  id: number; nombre: string; stock: number; stock_minimo: number; bajo_minimo: boolean;
}
export interface Indicadores {
  citas_totales: number; citas_atendidas: number; tasa_ausentismo_pct: number;
  resultados_criticos: number; medicamentos_bajo_minimo: number;
  ingresos_mes_actual: number; cartera_pendiente: number; eventos_bitacora: number;
}

@Injectable({ providedIn: 'root' })
export class ApiService {
  private http = inject(HttpClient);

  login(email: string, password: string): Observable<any> {
    return this.http.post(`${BASE}/auth/login`, { email, password });
  }
  verificarMfa(mfa_token: string, codigo: string): Observable<any> {
    return this.http.post(`${BASE}/auth/mfa`, { mfa_token, codigo });
  }
  yo(): Observable<any> { return this.http.get(`${BASE}/auth/me`); }

  pacientes(): Observable<Paciente[]> { return this.http.get<Paciente[]>(`${BASE}/pacientes`); }
  crearPaciente(datos: any): Observable<Paciente> {
    return this.http.post<Paciente>(`${BASE}/pacientes`, datos);
  }

  citas(): Observable<Cita[]> { return this.http.get<Cita[]>(`${BASE}/citas`); }
  agendarCita(datos: any): Observable<Cita> { return this.http.post<Cita>(`${BASE}/citas`, datos); }
  medicos(): Observable<any[]> { return this.http.get<any[]>(`${BASE}/citas/medicos`); }
  cambiarEstadoCita(id: number, estado: string): Observable<any> {
    return this.http.patch(`${BASE}/citas/${id}/estado?estado=${estado}`, {});
  }

  inventario(): Observable<Medicamento[]> {
    return this.http.get<Medicamento[]>(`${BASE}/farmacia/inventario`);
  }
  despachar(receta_id: number): Observable<any> {
    return this.http.post(`${BASE}/farmacia/despachar`, { receta_id });
  }

  indicadores(): Observable<Indicadores> {
    return this.http.get<Indicadores>(`${BASE}/reportes/indicadores`);
  }
  ingresos(anio: number): Observable<any[]> {
    return this.http.get<any[]>(`${BASE}/reportes/ingresos-mensuales?anio=${anio}`);
  }
  bitacora(): Observable<any[]> { return this.http.get<any[]>(`${BASE}/bitacora`); }
}
