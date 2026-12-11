
import unittest
from game import PegSolitaire
import tempfile


class TestPegSolitaire(unittest.TestCase):

    # User Story 1: Choose a board size
    # AC 1.3
    def test_choose_board_size(self):
        game = PegSolitaire(board_size=7, board_type="English")

        game.change_board(9, "English")

        # Verify the board size was changed
        self.assertEqual(game.board_size, 9)

        # Verify the board has the correct dimensions
        self.assertEqual(len(game.board), 9)

        for row in game.board:
            self.assertEqual(len(row), 9)


    # User Story 2: Choose the board type
    # AC 2.2
    def test_choose_board_type(self):
        game = PegSolitaire(board_size=7, board_type="English")

        game.change_board(7, "Diamond")

        # Verify the board type was changed
        self.assertEqual(game.board_type, "Diamond")

        # Verify the board contains the correct positions
        self.assertIsNone(game.board[0][0])
        self.assertEqual(game.board[0][3], 1)
        self.assertEqual(game.board[3][3], 0)


    # User Story 3: Start a new game
    # AC 3.2
    def test_new_game_initialization(self):
        game = PegSolitaire(board_size=7, board_type="English")

        game.new_game()

        # Center position should be empty
        self.assertEqual(game.board[3][3], 0)

        # All other playable positions should contain pegs
        for row in range(7):
            for col in range(7):
                if game.board[row][col] is not None:
                    if (row, col) != (3, 3):
                        self.assertEqual(game.board[row][col], 1)


    # User Story 4: Make a move
    # AC 4.1 and 4.3
    def test_valid_move(self):
        game = PegSolitaire(board_size=7, board_type="English")
        game.new_game()

        # Move peg from (3, 1) over (3, 2) into (3, 3)
        result = game.make_move((3, 1), (3, 3))

        self.assertTrue(result)

        # Starting position is now empty
        self.assertEqual(game.board[3][1], 0)

        # Jumped peg has been removed
        self.assertEqual(game.board[3][2], 0)

        # Destination now contains the moved peg
        self.assertEqual(game.board[3][3], 1)


    # User Story 5: A game is over
    # AC 5.1 and 5.2
    def test_game_over_with_one_peg(self):
        game = PegSolitaire(board_size=7, board_type="English")
        game.new_game()

        # Remove all pegs except the center
        for row in range(7):
            for col in range(7):
                if game.board[row][col] is not None:
                    game.board[row][col] = 0

        game.board[3][3] = 1

        # Game should be over
        self.assertTrue(game.is_game_over())

        # Exactly one peg should remain
        peg_count = sum(
            cell == 1
            for row in game.board
            for cell in row
        )

        self.assertEqual(peg_count, 1)


    def test_automated_move(self):
        game = PegSolitaire()

        initial_pegs = sum(
            row.count(1) for row in game.board
        )

        result = game.make_automated_move()

        remaining_pegs = sum(
            row.count(1) for row in game.board
        )

        self.assertTrue(result)
        self.assertEqual(
            remaining_pegs,
            initial_pegs - 1
        )


    def test_randomize_board(self):
        game = PegSolitaire()

        # Count pegs before randomization
        original_pegs = sum(
            row.count(1) for row in game.board
        )

        # Record valid board positions
        original_valid_cells = [
            (r, c)
            for r in range(game.board_size)
            for c in range(game.board_size)
            if game.board[r][c] is not None
        ]

        # Randomize the board
        game.randomize_board()

        # Count pegs after randomization
        randomized_pegs = sum(
            row.count(1) for row in game.board
        )

        randomized_valid_cells = [
            (r, c)
            for r in range(game.board_size)
            for c in range(game.board_size)
            if game.board[r][c] is not None
        ]

        # Verify peg count is unchanged
        self.assertEqual(original_pegs, randomized_pegs)

        # Verify board shape is unchanged
        self.assertEqual(
            original_valid_cells,
            randomized_valid_cells
        )


    def test_game_rating(self):
        game = PegSolitaire()

        # An active game should have no rating
        self.assertIsNone(game.get_game_rating())

        # Create a completed game with one peg
        for row in range(game.board_size):
            for col in range(game.board_size):
                if game.board[row][col] is not None:
                    game.board[row][col] = 0

        game.board[3][3] = 1

        self.assertEqual(
            game.get_game_rating(),
            "Outstanding"
        )


    # User Story 20: Record a game
    # AC 20.1 and 20.2
    def test_record_manual_move(self):
        game = PegSolitaire()

        # Begin recording
        game.start_recording()

        # Make a valid move
        result = game.make_move((3, 1), (3, 3))

        # Verify the move succeeded
        self.assertTrue(result)

        # Verify exactly one event was recorded
        self.assertEqual(len(game.recorded_events), 1)

        # Verify the recorded event contains the correct move
        expected_event = {
            "type": "move",
            "start": [3, 1],
            "end": [3, 3]
        }

        self.assertEqual(game.recorded_events[0], expected_event)


    # User Story 20: Record a game
    # AC 20.4
    def test_record_automated_move(self):
        game = PegSolitaire()

        # Begin recording
        game.start_recording()

        # Let the computer make a move
        result = game.make_automated_move()

        # Verify the automated move succeeded
        self.assertTrue(result)

        # Verify exactly one event was recorded
        self.assertEqual(len(game.recorded_events), 1)

        # Verify the event is a move
        event = game.recorded_events[0]
        self.assertEqual(event["type"], "move")

        # Verify the recorded positions contain two coordinates
        self.assertEqual(len(event["start"]), 2)
        self.assertEqual(len(event["end"]), 2)

        # Verify that the move reduced the peg count by one
        initial_pegs = sum(row.count(1) for row in game.initial_board)
        remaining_pegs = sum(row.count(1) for row in game.board)

        self.assertEqual(remaining_pegs, initial_pegs - 1)


    # User Story 20: Record a game
    # AC 20.3
    def test_record_randomization(self):
        game = PegSolitaire()

        # Begin recording
        game.start_recording()

        # Randomize the board
        game.randomize_board()

        # Verify exactly one event was recorded
        self.assertEqual(len(game.recorded_events), 1)

        # Verify the event type
        event = game.recorded_events[0]
        self.assertEqual(event["type"], "randomize")

        # Verify the recorded board matches the actual board
        self.assertEqual(event["board"], game.board)

        # Verify the number of pegs hasn't changed
        initial_pegs = sum(row.count(1) for row in game.initial_board)
        remaining_pegs = sum(row.count(1) for row in game.board)

        self.assertEqual(initial_pegs, remaining_pegs)

        # Verify the recorded board is a separate copy
        self.assertIsNot(event["board"], game.board)


    # User Stories 20 and 21: Record and replay a game
    # AC 20.6, 21.1 and 21.2
    def test_save_and_load_recording(self):
        game = PegSolitaire()

        # Start recording and make a move
        game.start_recording()
        game.make_move((3, 1), (3, 3))
        game.stop_recording()

        # Create a temporary JSON file
        with tempfile.TemporaryDirectory() as temp_dir:
            filename = f"{temp_dir}/test_recording.json"

            # Save the recording
            self.assertTrue(game.save_recording(filename))

            # Create a separate game to load it
            loaded_game = PegSolitaire()
            self.assertTrue(loaded_game.load_recording(filename))

            # Verify board settings were restored
            self.assertEqual(
                loaded_game.board_size,
                game.board_size
            )

            self.assertEqual(
                loaded_game.board_type,
                game.board_type
            )

            # Verify the initial board was restored
            self.assertEqual(
                loaded_game.board,
                game.initial_board
            )

            # Verify recorded events were restored
            self.assertEqual(
                loaded_game.recorded_events,
                game.recorded_events
            )

            # Verify replay starts at the beginning
            self.assertEqual(loaded_game.replay_index, 0)


    # User Story 21: Replay a recorded game
    # AC 21.3, 21.4 and final board portion of 21.6
    def test_replay_recorded_game(self):
        game = PegSolitaire()

        # Record a sequence of actions
        game.start_recording()

        game.make_move((3, 1), (3, 3))
        game.randomize_board()

        # Save the expected final board
        expected_board = [
            row.copy() for row in game.board
        ]

        game.stop_recording()

        # Save and reload the recording
        with tempfile.TemporaryDirectory() as temp_dir:
            filename = f"{temp_dir}/test_replay.json"

            game.save_recording(filename)

            replay_game = PegSolitaire()
            replay_game.load_recording(filename)

            # Replay all recorded events
            while replay_game.replay_next_event():
                pass

            # Verify the final board matches the original
            self.assertEqual(
                replay_game.board,
                expected_board
            )

            # Verify all events were replayed
            self.assertEqual(
                replay_game.replay_index,
                len(replay_game.recorded_events)
            )

            # Verify replay stops when no events remain
            self.assertFalse(
                replay_game.replay_next_event()
            )


    # Sprint 5: Additional unit tests to improve code coverage

    def test_invalid_board_size(self):

        # Attempt to initialize a board with an invalid size
        with self.assertRaises(ValueError):
            PegSolitaire(board_size=6)


    def test_invalid_board_type(self):

        # Attempt to initialize a board with an invalid type
        with self.assertRaises(ValueError):
            PegSolitaire(board_type="Invalid")


    def test_invalid_board_change(self):
        game = PegSolitaire()

        # Attempt to change to an invalid board size
        with self.assertRaises(ValueError):
            game.change_board(6, "English")

        # Attempt to change to an invalid board type
        with self.assertRaises(ValueError):
            game.change_board(7, "Invalid")

        # Verify the original board settings are unchanged
        self.assertEqual(game.board_size, 7)
        self.assertEqual(game.board_type, "English")


    def test_hexagonal_board(self):
        game = PegSolitaire(
            board_size=7,
            board_type="Hexagonal"
        )

        # Verify an invalid position contains None
        self.assertIsNone(game.board[0][0])

        # Verify a playable position contains a peg
        self.assertEqual(game.board[0][3], 1)

        # Verify the center position is empty
        self.assertEqual(game.board[3][3], 0)

        # Verify a valid move on the Hexagonal board
        self.assertTrue(
            game.is_valid_move((3, 1), (3, 3))
        )

        # Verify an unsupported diagonal direction is rejected
        self.assertFalse(
            game.is_valid_move((1, 1), (3, 3))
        )


    def test_invalid_move_direction(self):
        game = PegSolitaire()

        # Save the original board state
        original_board = [
            row.copy() for row in game.board
        ]

        # Attempt to move a peg only one space
        result = game.make_move((3, 2), (3, 3))

        # Verify the move was rejected
        self.assertFalse(result)

        # Verify the board is unchanged
        self.assertEqual(game.board, original_board)


    def test_out_of_bounds_move(self):
        game = PegSolitaire()

        # Save the original board state
        original_board = [
            row.copy() for row in game.board
        ]

        # Attempt to move from outside the board
        self.assertFalse(
            game.make_move((-1, 3), (3, 3))
        )

        # Attempt to move to a position outside the board
        self.assertFalse(
            game.make_move((3, 5), (3, 7))
        )

        # Verify the board is unchanged
        self.assertEqual(game.board, original_board)


    def test_move_into_occupied_cell(self):
        game = PegSolitaire()

        # Save the original board state
        original_board = [
            row.copy() for row in game.board
        ]

        # Attempt to move into a position containing a peg
        result = game.make_move((3, 0), (3, 2))

        # Verify the move was rejected
        self.assertFalse(result)

        # Verify the board is unchanged
        self.assertEqual(game.board, original_board)


    def test_game_over_with_no_valid_moves(self):
        game = PegSolitaire()

        # Remove all pegs from the board
        for row in range(game.board_size):
            for col in range(game.board_size):
                if game.board[row][col] is not None:
                    game.board[row][col] = 0

        # Place two isolated pegs on the board
        game.board[3][0] = 1
        game.board[3][6] = 1

        # Verify there are no valid moves remaining
        self.assertFalse(game.has_valid_moves())

        # Verify the game is over
        self.assertTrue(game.is_game_over())

        # Verify the game was lost
        self.assertEqual(game.get_game_result(), "Lose")

        # Verify a manual move cannot be made after game over
        self.assertFalse(
            game.make_move((3, 0), (3, 2))
        )

        # Verify an automated move cannot be made after game over
        self.assertFalse(game.make_automated_move())


    def test_game_results(self):
        game = PegSolitaire()

        # Verify the result of an active game
        self.assertEqual(
            game.get_game_result(),
            "Game is still in progress"
        )

        # Remove all pegs except the center
        for row in range(game.board_size):
            for col in range(game.board_size):
                if game.board[row][col] is not None:
                    game.board[row][col] = 0

        game.board[3][3] = 1

        # Verify the game was won
        self.assertEqual(
            game.get_game_result(),
            "Win"
        )


    def test_remaining_game_ratings(self):
        game = PegSolitaire()

        # Remove all pegs from the board
        for row in range(game.board_size):
            for col in range(game.board_size):
                if game.board[row][col] is not None:
                    game.board[row][col] = 0

        # Place two isolated pegs on the board
        game.board[3][0] = 1
        game.board[3][6] = 1

        # Verify the rating for two remaining pegs
        self.assertEqual(
            game.get_game_rating(),
            "Very Good"
        )

        # Add a third isolated peg
        game.board[0][3] = 1

        # Verify the rating for three remaining pegs
        self.assertEqual(
            game.get_game_rating(),
            "Good"
        )

        # Add a fourth isolated peg
        game.board[6][3] = 1

        # Verify the rating for four remaining pegs
        self.assertEqual(
            game.get_game_rating(),
            "Average"
        )


    def test_save_without_recording(self):
        game = PegSolitaire()

        # Attempt to save a game that has not been recorded
        result = game.save_recording()

        # Verify no recording was saved
        self.assertFalse(result)


    def test_invalid_replay_events(self):
        game = PegSolitaire()

        # Create a recorded event containing an invalid move
        game.replay_index = 0
        game.recorded_events = [
            {
                "type": "move",
                "start": [3, 2],
                "end": [3, 3]
            }
        ]

        # Verify replay rejects the invalid move
        with self.assertRaises(ValueError):
            game.replay_next_event()

        # Create a recorded event with an invalid event type
        game.replay_index = 0
        game.recorded_events = [
            {
                "type": "unknown"
            }
        ]

        # Verify replay rejects the unknown event type
        with self.assertRaises(ValueError):
            game.replay_next_event()


if __name__ == "__main__":
    unittest.main()
