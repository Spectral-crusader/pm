import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { KanbanBoard } from "@/components/KanbanBoard";
import { initialData } from "@/lib/kanban";
import * as api from "@/lib/api";

vi.mock("@/lib/api");

beforeEach(() => {
  vi.resetAllMocks();
  vi.mocked(api.getBoard).mockResolvedValue(structuredClone(initialData));
  vi.mocked(api.saveBoard).mockResolvedValue();
});

const getColumns = () => screen.findAllByTestId(/column-/i);

describe("KanbanBoard", () => {
  it("loads and renders the board from the backend", async () => {
    render(<KanbanBoard />);
    expect(await getColumns()).toHaveLength(5);
    expect(api.getBoard).toHaveBeenCalled();
  });

  it("persists a column rename", async () => {
    render(<KanbanBoard />);
    const column = (await getColumns())[0];
    const input = within(column).getByLabelText("Column title");
    await userEvent.clear(input);
    await userEvent.type(input, "New Name");
    expect(input).toHaveValue("New Name");
    expect(api.saveBoard).toHaveBeenCalled();
  });

  it("adds and removes a card, persisting each change", async () => {
    render(<KanbanBoard />);
    const column = (await getColumns())[0];

    const addButton = within(column).getByRole("button", { name: /add a card/i });
    await userEvent.click(addButton);
    await userEvent.type(within(column).getByPlaceholderText(/card title/i), "New card");
    await userEvent.type(within(column).getByPlaceholderText(/details/i), "Notes");
    await userEvent.click(within(column).getByRole("button", { name: /add card/i }));

    expect(within(column).getByText("New card")).toBeInTheDocument();
    expect(api.saveBoard).toHaveBeenCalled();

    const deleteButton = within(column).getByRole("button", {
      name: /delete new card/i,
    });
    await userEvent.click(deleteButton);
    expect(within(column).queryByText("New card")).not.toBeInTheDocument();
  });
});
