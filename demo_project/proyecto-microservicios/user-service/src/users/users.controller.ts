import { Body, Controller, Delete, Get, Param, Patch, Query, UseGuards } from "@nestjs/common";
import { JwtAuthGuard } from "../auth/jwt-auth.guard";
import { Roles } from "../auth/roles.decorator";
import { UsersService } from "./users.service";

@Controller("users")
@UseGuards(JwtAuthGuard)
export class UsersController {
  constructor(private readonly usersService: UsersService) {}

  @Get(":id")
  async getProfile(@Param("id") id: string) {
    return this.usersService.findById(id);
  }

  @Patch(":id")
  async updateProfile(@Param("id") id: string, @Body() payload: any) {
    return this.usersService.update(id, payload);
  }

  @Get()
  @Roles("admin")
  async list(@Query("take") take = 20) {
    return this.usersService.findAll(Math.min(+take, 100));
  }

  @Delete(":id")
  async remove(@Param("id") id: string) {
    return this.usersService.remove(id);
  }
}
