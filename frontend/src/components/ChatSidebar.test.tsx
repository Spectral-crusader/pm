import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ChatSidebar } from "@/components/ChatSidebar";
import { initialData } from "@/lib/kanban";
import * as api from "@/lib/api";

vi.mock("@/lib/api");

beforeEach(() => {
  vi.resetAllMocks();
});

const send = async (text: string) => {
  await userEvent.type(screen.getByLabelText("Message the assistant"), text);
  await userEvent.click(screen.getByRole("button", { name: /send/i }));
};

describe("ChatSidebar", () => {
  it("shows the user message and the assistant reply", async () => {
    vi.mocked(api.sendChat).mockResolvedValue({
      reply: "Done!",
      board_updated: false,
      board: initialData,
    });
    render(<ChatSidebar onBoardChange={vi.fn()} />);

    await send("hello");

    expect(screen.getByText("hello")).toBeInTheDocument();
    expect(await screen.findByText("Done!")).toBeInTheDocument();
    expect(api.sendChat).toHaveBeenCalledWith("hello", []);
  });

  it("disables the input while a reply is pending", async () => {
    let resolve: (value: api.ChatResult) => void = () => {};
    vi.mocked(api.sendChat).mockReturnValue(
      new Promise<api.ChatResult>((r) => {
        resolve = r;
      })
    );
    render(<ChatSidebar onBoardChange={vi.fn()} />);

    await send("hi");
    expect(screen.getByLabelText("Message the assistant")).toBeDisabled();

    resolve({ reply: "hi back", board_updated: false, board: initialData });
    await waitFor(() =>
      expect(screen.getByLabelText("Message the assistant")).not.toBeDisabled()
    );
  });

  it("refreshes the board when the assistant updates it", async () => {
    const nextBoard = { ...initialData, columns: [] };
    vi.mocked(api.sendChat).mockResolvedValue({
      reply: "Added a card.",
      board_updated: true,
      board: nextBoard,
    });
    const onBoardChange = vi.fn();
    render(<ChatSidebar onBoardChange={onBoardChange} />);

    await send("add a card");

    await waitFor(() => expect(onBoardChange).toHaveBeenCalledWith(nextBoard));
  });

  it("shows an error when the request fails", async () => {
    vi.mocked(api.sendChat).mockRejectedValue(new Error("boom"));
    render(<ChatSidebar onBoardChange={vi.fn()} />);

    await send("hi");

    expect(await screen.findByRole("alert")).toHaveTextContent(/something went wrong/i);
  });
});
