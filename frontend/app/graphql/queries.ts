// ---------------------------------------------------------------------------
// User
// ---------------------------------------------------------------------------

export const ME_QUERY = `
  query Me {
    me {
      id
      email
      firstName
      lastName
      role
      avatar
      phone
    }
  }
`

// ---------------------------------------------------------------------------
// Categories
// ---------------------------------------------------------------------------

export const CATEGORIES_QUERY = `
  query Categories {
    categories {
      id
      name
      slug
      description
      icon
      image
      parentId
      sortOrder
      isActive
      createdAt
    }
  }
`

export const CATEGORY_TREE_QUERY = `
  query CategoryTree {
    categoryTree {
      id
      name
      slug
      icon
      image
      children {
        id
        name
        slug
        icon
        image
        children {
          id
          name
          slug
          icon
          image
          children {
            id
            name
            slug
            icon
            image
            children {
              id
              name
              slug
              icon
              image
            }
          }
        }
      }
    }
  }
`

// ---------------------------------------------------------------------------
// Products
// ---------------------------------------------------------------------------

export const PRODUCTS_QUERY = `
  query Products(
    $first: Int = 20
    $after: String
    $categoryId: PyObjectId
    $vendorId: PyObjectId
    $minPrice: Float
    $maxPrice: Float
    $minRating: Float
    $inStock: Boolean
    $isFeatured: Boolean
    $sortBy: String
    $sortOrder: String
    $search: String
  ) {
    products(
      first: $first
      after: $after
      categoryId: $categoryId
      vendorId: $vendorId
      minPrice: $minPrice
      maxPrice: $maxPrice
      minRating: $minRating
      inStock: $inStock
      isFeatured: $isFeatured
      sortBy: $sortBy
      sortOrder: $sortOrder
      search: $search
    ) {
      edges {
        node {
          id
          name
          slug
          description
          shortDescription
          vendorId
          vendorName
          categoryId
          categoryName
          images
          price
          compareAtPrice
          variants {
            name
            sku
            price
            compareAtPrice
            stock
            attributes
          }
          stock
          sku
          tags
          status
          rating
          reviewCount
          isFeatured
          createdAt
          updatedAt
        }
        cursor
      }
      pageInfo {
        hasNextPage
        endCursor
      }
      totalCount
    }
  }
`

export const PRODUCT_QUERY = `
  query Product($slug: String!) {
    product(slug: $slug) {
      id
      name
      slug
      description
      shortDescription
      vendorId
      vendorName
      categoryId
      categoryName
      images
      price
      compareAtPrice
      variants {
        name
        sku
        price
        compareAtPrice
        stock
        attributes
      }
      stock
      sku
      tags
      status
      rating
      reviewCount
      isFeatured
      createdAt
      updatedAt
    }
  }
`

export const FEATURED_PRODUCTS_QUERY = `
  query FeaturedProducts($limit: Int = 8) {
    featuredProducts(limit: $limit) {
      id
      name
      slug
      shortDescription
      vendorName
      categoryName
      images
      price
      compareAtPrice
      stock
      rating
      reviewCount
      isFeatured
      createdAt
    }
  }
`

// ---------------------------------------------------------------------------
// Vendors
// ---------------------------------------------------------------------------

export const VENDORS_QUERY = `
  query Vendors {
    vendors {
      id
      userId
      storeName
      slug
      description
      logo
      banner
      status
      rating
      totalSales
      totalRevenue
      createdAt
    }
  }
`

export const VENDOR_QUERY = `
  query Vendor($slug: String!) {
    vendor(slug: $slug) {
      id
      userId
      storeName
      slug
      description
      logo
      banner
      status
      rating
      totalSales
      totalRevenue
      createdAt
    }
  }
`

// ---------------------------------------------------------------------------
// Orders
// ---------------------------------------------------------------------------

export const MY_ORDERS_QUERY = `
  query MyOrders {
    myOrders {
      id
      userId
      orderNumber
      items {
        productId
        productName
        productImage
        variantName
        vendorId
        quantity
        price
        total
      }
      subtotal
      shippingCost
      tax
      total
      status
      shippingAddress {
        firstName
        lastName
        street
        city
        state
        zipCode
        country
        phone
      }
      trackingNumber
      createdAt
      updatedAt
    }
  }
`

export const ORDER_QUERY = `
  query Order($orderNumber: String!) {
    order(orderNumber: $orderNumber) {
      id
      userId
      orderNumber
      items {
        productId
        productName
        productImage
        variantName
        vendorId
        quantity
        price
        total
      }
      subtotal
      shippingCost
      tax
      total
      status
      shippingAddress {
        firstName
        lastName
        street
        city
        state
        zipCode
        country
        phone
      }
      trackingNumber
      createdAt
      updatedAt
    }
  }
`

// ---------------------------------------------------------------------------
// Reviews
// ---------------------------------------------------------------------------

export const PRODUCT_REVIEWS_QUERY = `
  query ProductReviews($productId: PyObjectId!) {
    productReviews(productId: $productId) {
      id
      userId
      userName
      productId
      rating
      title
      comment
      createdAt
    }
  }
`

// ---------------------------------------------------------------------------
// Cart
// ---------------------------------------------------------------------------

export const CART_QUERY = `
  query Cart {
    cart {
      items {
        productId
        productName
        productImage
        variantName
        price
        quantity
        stock
      }
      subtotal
      itemCount
    }
  }
`

// ---------------------------------------------------------------------------
// Search
// ---------------------------------------------------------------------------

export const SEARCH_QUERY = `
  query Search(
    $query: String!
    $categoryId: String
    $minPrice: Float
    $maxPrice: Float
    $page: Int = 1
    $perPage: Int = 20
  ) {
    search(
      query: $query
      categoryId: $categoryId
      minPrice: $minPrice
      maxPrice: $maxPrice
      page: $page
      perPage: $perPage
    ) {
      products {
        id
        name
        slug
        shortDescription
        vendorId
        vendorName
        categoryId
        categoryName
        images
        price
        compareAtPrice
        stock
        rating
        reviewCount
        isFeatured
        createdAt
      }
      total
      facets {
        categories {
          label
          value
          count
        }
        priceRanges {
          label
          value
          count
        }
      }
    }
  }
`

export const SEARCH_SUGGESTIONS_QUERY = `
  query SearchSuggestions($query: String!, $limit: Int = 5) {
    searchSuggestions(query: $query, limit: $limit) {
      name
      slug
      image
      price
    }
  }
`

// ---------------------------------------------------------------------------
// Seller / Vendor Analytics (placeholders)
// ---------------------------------------------------------------------------

export const SELLER_ORDERS_QUERY = `
  query SellerOrders($vendorId: PyObjectId!, $status: String) {
    sellerOrders(vendorId: $vendorId, status: $status) {
      id
      userId
      orderNumber
      items {
        productId
        productName
        productImage
        variantName
        vendorId
        quantity
        price
        total
      }
      subtotal
      shippingCost
      tax
      total
      status
      shippingAddress {
        firstName
        lastName
        street
        city
        state
        zipCode
        country
        phone
      }
      trackingNumber
      createdAt
      updatedAt
    }
  }
`

export const VENDOR_ANALYTICS_QUERY = `
  query VendorAnalytics($vendorId: PyObjectId!) {
    vendorAnalytics(vendorId: $vendorId) {
      totalRevenue
      totalOrders
      totalProducts
      averageRating
      revenueChart {
        date
        revenue
        orders
      }
      orderStatusBreakdown {
        status
        count
      }
      topProducts {
        productId
        name
        revenue
        unitsSold
      }
      recentReviewsCount
    }
  }
`

// ---------------------------------------------------------------------------
// Wishlist
// ---------------------------------------------------------------------------

export const MY_WISHLIST_QUERY = `
  query MyWishlist {
    myWishlist {
      id
      name
      slug
      shortDescription
      vendorName
      images
      price
      compareAtPrice
      stock
      rating
      reviewCount
      createdAt
    }
  }
`
