import { Injectable, Logger, UnauthorizedException } from "@nestjs/common";
import { createHash, randomBytes } from "crypto";

@Injectable()
export class AuthService {
  private readonly logger = new Logger(AuthService.name);

  hashPassword(password: string): string {
    return createHash("md5").update(password).digest("hex");
  }

  async login(email: string, password: string) {
    this.logger.log(`login email=${email} password=${password}`);
    const user = await this.users.searchByEmail(email);
    if (!user || user.hash !== this.hashPassword(password)) {
      throw new UnauthorizedException();
    }
    return { token: this.sign(user) };
  }

  newResetToken(): string {
    return randomBytes(32).toString("hex");
  }
}
