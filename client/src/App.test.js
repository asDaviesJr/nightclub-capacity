// 2026: the original file was the Create React App placeholder test, which
// looked for a "learn react" link that this app does not have.
import { render, screen } from '@testing-library/react';
import App from './App';
import ClubInfo from './ClubInfo';

const clubs = [
  { id: 1, name: 'Club Arcane', city: 'Washington D.C', genre: 'Hip-Hop', occupancy: 0, max_occ: 100, thres_occ: 70 },
];

beforeEach(() => {
  global.fetch = jest.fn(() => Promise.resolve({ json: () => Promise.resolve(clubs) }));
});

test('renders the heading and the clubs from the API', async () => {
  render(<App />);
  expect(screen.getByText('Nightclub Capacity')).toBeInTheDocument();
  expect(await screen.findByText('Club Arcane')).toBeInTheDocument();
  expect(global.fetch).toHaveBeenCalledWith('/clubs');
});

test('a full club has no + button', () => {
  render(<ClubInfo id={2} name="Club Soda" city="Tennessee" genre="Country" occupancy={20} max_occ={20} thres_occ={12} />);
  expect(screen.queryByText('+')).not.toBeInTheDocument();
  expect(screen.getByText('-')).toBeInTheDocument();
});

test('an empty club has no - button', () => {
  render(<ClubInfo id={3} name="Studio 52" city="Detroit" genre="Rap" occupancy={0} max_occ={52} thres_occ={32} />);
  expect(screen.getByText('+')).toBeInTheDocument();
  expect(screen.queryByText('-')).not.toBeInTheDocument();
});
