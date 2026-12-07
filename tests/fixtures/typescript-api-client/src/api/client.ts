export interface User {
  id: string;
  email: string;
  profile?: { name: string; avatarUrl?: string };
}

export async function getUserName(id: string): Promise<string> {
  const res = await fetch(`/api/users/${id}`);
  const user = (await res.json()) as User;
  return user.profile!.name;
}
