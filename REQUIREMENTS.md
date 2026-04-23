# MyGarden - Requirements Specification

## Project Overview

**Project Name:** MyGarden
**Type:** Web-based marketplace platform (with future mobile app support)
**Core Functionality:** A platform connecting gardeners who have produce to sell with buyers who want to reserve and purchase fresh, local garden produce. Gardeners advertise their gardens and available produce, buyers reserve items in advance, and deliveries occur at harvest time.
**Target Users:** Home gardeners with surplus produce, and buyers seeking fresh local produce

---

## User Roles

### 1. Gardener (Seller)
- Creates and manages garden profile
- Posts garden listings with photos and available produce
- Sets pricing and availability
- Receives and manages reservations
- Tracks delivery status

### 2. Buyer
- Browses gardens and produce listings
- Makes reservations for upcoming harvests
- Receives deliveries and confirms receipt
- Manages order history

### 3. Admin (Future)
- Platform management and moderation
- User support

---

## Feature Requirements

### Authentication & User Management
- User registration (email/password or social login)
- User login/logout
- Profile management (name, contact info, profile photo)
- Role selection (Gardener or Buyer, or both)
- Password reset functionality

### Garden & Produce Listing (Gardener)
- Create garden listing with:
  - Garden name and description
  - Location (city/area)
  - Photos (multiple images)
  - Available produce with品种, quantity, price per unit
  - Estimated harvest date/season
  - Delivery options (pickup, delivery, or both)
- Edit and delete listings
- Mark listing as "sold out" or "unavailable"

### Browse & Discovery (Buyer)
- Search gardens by location/name
- Filter by produce type, price range, harvest date
- View garden details and available produce
- View gardener ratings and reviews

### Reservation System
- Reserve produce items with quantity
- View pending reservations
- Receive confirmation with pickup/delivery details
- Cancel reservation (with policy)
- View order history

### Notifications
- Email or in-app notifications for:
  - New reservation received (gardener)
  - Reservation confirmed (buyer)
  - Upcoming harvest reminder
  - Delivery status updates

### Review & Rating
- Buyers can rate gardeners after delivery
- Leave text reviews
- Display average rating on garden profile

### Delivery Management
- Track delivery status (preparing, out for delivery, delivered)
- Mark items as delivered
- Confirm receipt (buyer)

---

## Technical Requirements

### Frontend
- Responsive design (mobile-friendly, as app coming later)
- Clean, intuitive UI/UX
- Fast page loading
- Image upload and optimization

### Backend
- User authentication and authorization
- CRUD operations for listings and reservations
- Search and filtering functionality
- Email notification system

### Database
- User information storage
- Garden/produce listings
- Reservation/order data
- Reviews and ratings

### Future App Integration
- API-first architecture
- JSON responses for easy mobile app consumption
- User data synchronization

---

## User Stories

### As a Gardener:
1. "I can register and create a garden profile so buyers can find my garden"
2. "I can post photos of my garden and list available produce with prices"
3. "I can see when someone reserves my produce"
4. "I can update my listings and manage availability"
5. "I can receive reviews to build trust with buyers"

### As a Buyer:
1. "I can browse gardens near me and see what's available"
2. "I can reserve produce before harvest season"
3. "I can see my upcoming deliveries and history"
4. "I can rate gardeners after I receive my order"

---

## Non-Functional Requirements

- **Usability:** Interface must be simple enough for non-technical users
- **Performance:** Pages should load within 2-3 seconds
- **Security:** User data and passwords must be securely stored
- **Scalability:** Architecture should support future growth and mobile app

---

## Out of Scope (Current Phase)
- Payment processing (can be added later)
- Delivery tracking with GPS
- Messaging between users
- Admin panel

---

## Technology Stack Suggestions

**Option A (Simple):**
- HTML/CSS/JavaScript (vanilla or minimal framework)
- PHP with SQLite
- Local storage for demo

**Option B (Modern Full-Stack):**
- React or Vue.js frontend
- Node.js/Express backend
- MongoDB or PostgreSQL database

**Option C (Quick Prototype):**
- Python with Flask
- SQLite database
- Basic HTML templates

*Final technology choice to be determined based on development preference.*