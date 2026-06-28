import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { LoginForm } from "@/components/LoginForm";

beforeEach(() => {
  vi.stubGlobal("fetch", vi.fn());
});

afterEach(() => {
  vi.unstubAllGlobals();
});

const fetchMock = () => globalThis.fetch as ReturnType<typeof vi.fn>;

it("calls onSuccess after a successful login", async () => {
  fetchMock().mockResolvedValue({ ok: true });
  const onSuccess = vi.fn();
  render(<LoginForm onSuccess={onSuccess} />);

  await userEvent.type(screen.getByLabelText(/username/i), "user");
  await userEvent.type(screen.getByLabelText(/password/i), "password");
  await userEvent.click(screen.getByRole("button", { name: /sign in/i }));

  expect(onSuccess).toHaveBeenCalledWith("user");
  expect(fetchMock()).toHaveBeenCalledWith(
    "/api/login",
    expect.objectContaining({
      method: "POST",
      body: JSON.stringify({ username: "user", password: "password" }),
    })
  );
});

it("shows an error and does not call onSuccess on failure", async () => {
  fetchMock().mockResolvedValue({ ok: false });
  const onSuccess = vi.fn();
  render(<LoginForm onSuccess={onSuccess} />);

  await userEvent.type(screen.getByLabelText(/username/i), "user");
  await userEvent.type(screen.getByLabelText(/password/i), "wrong");
  await userEvent.click(screen.getByRole("button", { name: /sign in/i }));

  expect(await screen.findByRole("alert")).toBeInTheDocument();
  expect(onSuccess).not.toHaveBeenCalled();
});
