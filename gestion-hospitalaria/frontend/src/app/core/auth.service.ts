import { Injectable, signal } from '@angular/core';

@Injectable({ providedIn: 'root' })
export class AuthService {
  token = signal<string | null>(sessionStorage.getItem('token'));
  rol = signal<string | null>(sessionStorage.getItem('rol'));
  nombre = signal<string | null>(sessionStorage.getItem('nombre'));

  guardarSesion(token: string, rol: string, nombre: string): void {
    sessionStorage.setItem('token', token);
    sessionStorage.setItem('rol', rol);
    sessionStorage.setItem('nombre', nombre);
    this.token.set(token); this.rol.set(rol); this.nombre.set(nombre);
  }

  cerrarSesion(): void {
    sessionStorage.clear();
    this.token.set(null); this.rol.set(null); this.nombre.set(null);
  }

  autenticado(): boolean { return !!this.token(); }
  esAdmin(): boolean { return this.rol() === 'admin'; }
}
