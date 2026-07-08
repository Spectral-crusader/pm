import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { LoginForm } from "@/components/LoginForm";
import * as api from "@/lib/api";

vi.mock("@/lib/api");

describe("LoginForm", () => {
  beforeEach(() => {
    vi.resetAllMocks();
  });

  it("calls onSuccess when credentials are valid", async () => {
    vi.mocked(api.login).mockResolvedValue(true);
    const onSuccess = vi.fn();
    render(<LoginForm onSuccess={onSuccess} />);

    await userEvent.type(screen.getByLabelText("Username"), "user");
    await userEvent.type(screen.getByLabelText("Password"), "password");
    await userEvent.click(screen.getByRole("button", { name: /sign in/i }));

    expect(api.login).toHaveBeenCalledWith("user", "password");
    expect(onSuccess).toHaveBeenCalled();
  });

  it("shows an error when credentials are invalid", async () => {
    vi.mocked(api.login).mockResolvedValue(false);
    const onSuccess = vi.fn();
    render(<LoginForm onSuccess={onSuccess} />);

    await userEvent.type(screen.getByLabelText("Username"), "user");
    await userEvent.type(screen.getByLabelText("Password"), "wrong");
    await userEvent.click(screen.getByRole("button", { name: /sign in/i }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      /invalid username or password/i
    );
    expect(onSuccess).not.toHaveBeenCalled();
  });
});
