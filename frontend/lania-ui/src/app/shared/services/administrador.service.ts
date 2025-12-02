import { Injectable, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
// Asegurarse de importar las interfaces de Administrador
import { Administrador, AdministradorCreate, AdministradorUpdate } from '@shared/interfaces/administrador.interface'; 
import { environment } from '@environments/environment';

@Injectable({
  providedIn: 'root'
})
// ✅ Clase exportada correctamente: AdministradorService
export class AdministradorService {
  private http = inject(HttpClient);
  // ✅ CORRECCIÓN DE RUTA: Se añade la barra final '/' para evitar 404
  private apiUrl = `${environment.apiUrl}/admin/administradores/`;

  constructor() { }

  /**
   * Obtiene todos los administradores.
   * Llama a: /api/v1/admin/administradores/
   */
  getAll(): Observable<Administrador[]> {
    return this.http.get<Administrador[]>(this.apiUrl);
  }

  /**
   * Crea un nuevo administrador.
   * Llama a: /api/v1/admin/administradores/
   */
  create(adminData: AdministradorCreate): Observable<Administrador> {
    return this.http.post<Administrador>(this.apiUrl, adminData);
  }

  /**
   * Actualiza un administrador existente.
   * Llama a: /api/v1/admin/administradores/{id}
   */
  update(id: number, adminData: AdministradorUpdate): Observable<Administrador> {
    // La URL base ya termina en /, por lo que no se añade otra barra.
    return this.http.put<Administrador>(`${this.apiUrl}${id}`, adminData);
  }

  /**
   * Elimina un administrador por ID.
   * Llama a: /api/v1/admin/administradores/{id}
   */
  delete(id: number): Observable<void> {
    return this.http.delete<void>(`${this.apiUrl}${id}`);
  }
  
  /**
   * Envia un enlace de restablecimiento de contraseña.
   * Llama a: /api/v1/admin/administradores/{id}/send-reset-link
   */
  sendPasswordResetLink(id: number): Observable<{message: string}> {
    return this.http.post<{message: string}>(`${this.apiUrl}${id}/send-reset-link`, {});
  }
}