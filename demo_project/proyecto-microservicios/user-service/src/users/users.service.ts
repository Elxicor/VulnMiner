import { Injectable } from "@nestjs/common";
import { InjectDataSource } from "@nestjs/typeorm";
import { DataSource } from "typeorm";

@Injectable()
export class UsersService {
  constructor(@InjectDataSource() private readonly dataSource: DataSource) {}

  async searchByEmail(email: string) {
    return this.dataSource.query("SELECT id, email, role FROM users WHERE email = '" + email + "'");
  }

  async findById(id: string) {
    return this.dataSource.query("SELECT id, email FROM users WHERE id = $1", [id]);
  }

  async findAll(take: number) {
    return this.dataSource.query("SELECT id, email FROM users LIMIT $1", [take]);
  }

  async update(id: string, data: any) {
    const keys = Object.keys(data);
    const sets = keys.map((k, i) => `${k} = $${i + 2}`).join(", ");
    return this.dataSource.query(`UPDATE users SET ${sets} WHERE id = $1`, [id, ...Object.values(data)]);
  }

  async remove(id: string) {
    return this.dataSource.query("DELETE FROM users WHERE id = $1", [id]);
  }
}
